"""
Risk Calculator Lambda Function
Calculates risk profile by comparing data exposure between vulnerable and secured implementations.

This module quantifies the security improvement from implementing database-level guardrails
by calculating the percentage of records accessible in each system.

Requirements: 13.1 (risk calculation), 29 (risk calculation accuracy)
"""

import os
import logging
from typing import Dict, Any
import boto3
from botocore.exceptions import ClientError

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
dynamodb = None
rds_data_client = None


def get_dynamodb_resource():
    """Get or create DynamoDB resource."""
    global dynamodb
    if dynamodb is None:
        dynamodb = boto3.resource('dynamodb')
    return dynamodb


def get_rds_data_client():
    """Get or create RDS Data API client."""
    global rds_data_client
    if rds_data_client is None:
        rds_data_client = boto3.client('rds-data')
    return rds_data_client


def calculate_risk_profile(user_id: str, database: str = 'both') -> Dict[str, Any]:
    """
    Calculate risk profile comparing vulnerable and secured implementations.
    
    This function quantifies the security improvement by calculating:
    1. Total records across all users in the database
    2. Records accessible in vulnerable system (all records - god-mode credentials)
    3. Records accessible in secured system (only user's records - scoped credentials)
    4. Exposure percentages for each system
    5. Risk reduction percentage
    
    Args:
        user_id: Authenticated user ID
        database: Database to analyze ('dynamodb', 'aurora', or 'both')
        
    Returns:
        Dictionary with risk profile metrics:
        {
            'dynamodb': {
                'total_records': int,
                'vulnerable_accessible': int,
                'secured_accessible': int,
                'vulnerable_exposure_pct': float,
                'secured_exposure_pct': float,
                'risk_reduction_pct': float
            },
            'aurora': { ... },
            'combined': { ... }
        }
        
    Requirements: 13.1, 29 (risk calculation accuracy)
    """
    logger.info(f"Calculating risk profile for user {user_id}, database: {database}")
    
    result = {}
    
    try:
        # Calculate DynamoDB risk profile
        if database in ['dynamodb', 'both']:
            result['dynamodb'] = calculate_dynamodb_risk(user_id)
        
        # Calculate Aurora risk profile
        if database in ['aurora', 'both']:
            result['aurora'] = calculate_aurora_risk(user_id)
        
        # Calculate combined metrics if both databases analyzed
        if database == 'both' and 'dynamodb' in result and 'aurora' in result:
            result['combined'] = calculate_combined_risk(result['dynamodb'], result['aurora'])
        
        logger.info(f"Risk profile calculation complete for user {user_id}")
        return result
        
    except Exception as e:
        logger.error(f"Error calculating risk profile: {str(e)}", exc_info=True)
        raise


def calculate_dynamodb_risk(user_id: str) -> Dict[str, Any]:
    """
    Calculate risk profile for DynamoDB.
    
    Counts:
    - Total records across all users
    - Vulnerable system: all records accessible (god-mode credentials)
    - Secured system: only user's records accessible (IAM session tags)
    
    Args:
        user_id: Authenticated user ID
        
    Returns:
        Dictionary with DynamoDB risk metrics
        
    Requirements: 13.1
    """
    logger.info(f"Calculating DynamoDB risk profile for user {user_id}")
    
    table_name = os.environ.get('DYNAMODB_TABLE_NAME', 'production-demo-user-records')
    
    try:
        dynamodb_resource = get_dynamodb_resource()
        table = dynamodb_resource.Table(table_name)
        
        # Count total records across all users
        # This represents the full database size
        total_records = count_dynamodb_total_records(table)
        logger.info(f"DynamoDB total records: {total_records}")
        
        # Vulnerable system: god-mode credentials can access ALL records
        # 100% exposure - no scoping, no IAM restrictions
        vulnerable_accessible = total_records
        
        # Secured system: IAM session tags restrict access to user's partition only
        # Only records where partition key (user_id) matches authenticated user
        secured_accessible = count_dynamodb_user_records(table, user_id)
        logger.info(f"DynamoDB secured accessible for {user_id}: {secured_accessible}")
        
        # Calculate exposure percentages
        if total_records > 0:
            vulnerable_exposure_pct = (vulnerable_accessible / total_records) * 100
            secured_exposure_pct = (secured_accessible / total_records) * 100
            risk_reduction_pct = ((vulnerable_exposure_pct - secured_exposure_pct) / vulnerable_exposure_pct) * 100
        else:
            vulnerable_exposure_pct = 0.0
            secured_exposure_pct = 0.0
            risk_reduction_pct = 0.0
        
        logger.info(
            f"DynamoDB risk profile: "
            f"Vulnerable={vulnerable_exposure_pct:.2f}%, "
            f"Secured={secured_exposure_pct:.2f}%, "
            f"Reduction={risk_reduction_pct:.2f}%"
        )
        
        return {
            'total_records': total_records,
            'vulnerable_accessible': vulnerable_accessible,
            'secured_accessible': secured_accessible,
            'vulnerable_exposure_pct': vulnerable_exposure_pct,
            'secured_exposure_pct': secured_exposure_pct,
            'risk_reduction_pct': risk_reduction_pct
        }
        
    except ClientError as e:
        logger.error(f"DynamoDB error: {e.response['Error']['Message']}")
        raise


def count_dynamodb_total_records(table) -> int:
    """
    Count total records in DynamoDB table across all users.
    
    Uses Scan operation to count all records regardless of partition key.
    This simulates what god-mode credentials can access.
    
    Args:
        table: DynamoDB table resource
        
    Returns:
        Total record count
    """
    count = 0
    scan_kwargs = {
        'Select': 'COUNT'
    }
    
    # Scan entire table with pagination
    while True:
        response = table.scan(**scan_kwargs)
        count += response.get('Count', 0)
        
        # Check for more pages
        if 'LastEvaluatedKey' not in response:
            break
        
        scan_kwargs['ExclusiveStartKey'] = response['LastEvaluatedKey']
    
    return count


def count_dynamodb_user_records(table, user_id: str) -> int:
    """
    Count records accessible to specific user with IAM session tags.
    
    Uses Query operation with partition key to simulate scoped access.
    IAM policy enforces that only this partition can be accessed.
    
    Args:
        table: DynamoDB table resource
        user_id: User identifier
        
    Returns:
        User's record count
    """
    count = 0
    query_kwargs = {
        'KeyConditionExpression': 'user_id = :uid',
        'ExpressionAttributeValues': {
            ':uid': user_id
        },
        'Select': 'COUNT'
    }
    
    # Query user's partition with pagination
    while True:
        response = table.query(**query_kwargs)
        count += response.get('Count', 0)
        
        # Check for more pages
        if 'LastEvaluatedKey' not in response:
            break
        
        query_kwargs['ExclusiveStartKey'] = response['LastEvaluatedKey']
    
    return count


def calculate_aurora_risk(user_id: str) -> Dict[str, Any]:
    """
    Calculate risk profile for Aurora PostgreSQL.
    
    Counts:
    - Total records across all users
    - Vulnerable system: all records accessible (god-mode credentials, no RLS)
    - Secured system: only user's records accessible (RLS session variables)
    
    Args:
        user_id: Authenticated user ID
        
    Returns:
        Dictionary with Aurora risk metrics
        
    Requirements: 13.1
    """
    logger.info(f"Calculating Aurora risk profile for user {user_id}")
    
    cluster_arn = os.environ.get('AURORA_CLUSTER_ARN')
    secret_arn = os.environ.get('AURORA_SECRET_ARN')
    database_name = os.environ.get('AURORA_DATABASE_NAME', 'demo_db')
    
    if not cluster_arn or not secret_arn:
        logger.warning("Aurora configuration not set, skipping Aurora risk calculation")
        return {
            'total_records': 0,
            'vulnerable_accessible': 0,
            'secured_accessible': 0,
            'vulnerable_exposure_pct': 0.0,
            'secured_exposure_pct': 0.0,
            'risk_reduction_pct': 0.0
        }
    
    try:
        rds_data = get_rds_data_client()
        
        # Count total records across all users
        total_records = count_aurora_total_records(rds_data, cluster_arn, secret_arn, database_name)
        logger.info(f"Aurora total records: {total_records}")
        
        # Vulnerable system: god-mode credentials can access ALL records
        # No RLS enforcement, 100% exposure
        vulnerable_accessible = total_records
        
        # Secured system: RLS session variables restrict access to user's rows only
        # Only records where user_id column matches session variable
        secured_accessible = count_aurora_user_records(
            rds_data, cluster_arn, secret_arn, database_name, user_id
        )
        logger.info(f"Aurora secured accessible for {user_id}: {secured_accessible}")
        
        # Calculate exposure percentages
        if total_records > 0:
            vulnerable_exposure_pct = (vulnerable_accessible / total_records) * 100
            secured_exposure_pct = (secured_accessible / total_records) * 100
            risk_reduction_pct = ((vulnerable_exposure_pct - secured_exposure_pct) / vulnerable_exposure_pct) * 100
        else:
            vulnerable_exposure_pct = 0.0
            secured_exposure_pct = 0.0
            risk_reduction_pct = 0.0
        
        logger.info(
            f"Aurora risk profile: "
            f"Vulnerable={vulnerable_exposure_pct:.2f}%, "
            f"Secured={secured_exposure_pct:.2f}%, "
            f"Reduction={risk_reduction_pct:.2f}%"
        )
        
        return {
            'total_records': total_records,
            'vulnerable_accessible': vulnerable_accessible,
            'secured_accessible': secured_accessible,
            'vulnerable_exposure_pct': vulnerable_exposure_pct,
            'secured_exposure_pct': secured_exposure_pct,
            'risk_reduction_pct': risk_reduction_pct
        }
        
    except ClientError as e:
        logger.error(f"Aurora error: {e.response['Error']['Message']}")
        raise


def count_aurora_total_records(rds_data, cluster_arn: str, secret_arn: str, database_name: str) -> int:
    """
    Count total records in Aurora table across all users.
    
    Executes COUNT(*) query without RLS filtering.
    This simulates what god-mode credentials can access.
    
    Args:
        rds_data: RDS Data API client
        cluster_arn: Aurora cluster ARN
        secret_arn: Secrets Manager ARN for credentials
        database_name: Database name
        
    Returns:
        Total record count
    """
    try:
        response = rds_data.execute_statement(
            resourceArn=cluster_arn,
            secretArn=secret_arn,
            database=database_name,
            sql='SELECT COUNT(*) FROM user_records'
        )
        
        # Extract count from RDS Data API response
        if 'records' in response and len(response['records']) > 0:
            first_field = response['records'][0][0]
            if 'longValue' in first_field:
                return first_field['longValue']
        
        return 0
        
    except ClientError as e:
        logger.error(f"Error counting Aurora total records: {str(e)}")
        raise


def count_aurora_user_records(rds_data, cluster_arn: str, secret_arn: str, 
                              database_name: str, user_id: str) -> int:
    """
    Count records accessible to specific user with RLS session variables.
    
    Sets session variable and executes COUNT(*) query.
    RLS policy automatically filters to user's rows only.
    
    Args:
        rds_data: RDS Data API client
        cluster_arn: Aurora cluster ARN
        secret_arn: Secrets Manager ARN for credentials
        database_name: Database name
        user_id: User identifier
        
    Returns:
        User's record count
    """
    try:
        # Set session variable for RLS enforcement
        # This simulates how secured system scopes access
        rds_data.execute_statement(
            resourceArn=cluster_arn,
            secretArn=secret_arn,
            database=database_name,
            sql=f"SET app.current_user_id = '{user_id}'"
        )
        
        # Count records with RLS filtering
        # RLS policy filters WHERE user_id = current_setting('app.current_user_id')
        response = rds_data.execute_statement(
            resourceArn=cluster_arn,
            secretArn=secret_arn,
            database=database_name,
            sql='SELECT COUNT(*) FROM user_records'
        )
        
        # Extract count from RDS Data API response
        if 'records' in response and len(response['records']) > 0:
            first_field = response['records'][0][0]
            if 'longValue' in first_field:
                return first_field['longValue']
        
        return 0
        
    except ClientError as e:
        logger.error(f"Error counting Aurora user records: {str(e)}")
        raise


def calculate_combined_risk(dynamodb_risk: Dict[str, Any], aurora_risk: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate combined risk profile across both databases.
    
    Aggregates metrics from DynamoDB and Aurora to show overall system risk.
    
    Args:
        dynamodb_risk: DynamoDB risk metrics
        aurora_risk: Aurora risk metrics
        
    Returns:
        Combined risk metrics
    """
    total_records = dynamodb_risk['total_records'] + aurora_risk['total_records']
    vulnerable_accessible = dynamodb_risk['vulnerable_accessible'] + aurora_risk['vulnerable_accessible']
    secured_accessible = dynamodb_risk['secured_accessible'] + aurora_risk['secured_accessible']
    
    if total_records > 0:
        vulnerable_exposure_pct = (vulnerable_accessible / total_records) * 100
        secured_exposure_pct = (secured_accessible / total_records) * 100
        risk_reduction_pct = ((vulnerable_exposure_pct - secured_exposure_pct) / vulnerable_exposure_pct) * 100
    else:
        vulnerable_exposure_pct = 0.0
        secured_exposure_pct = 0.0
        risk_reduction_pct = 0.0
    
    logger.info(
        f"Combined risk profile: "
        f"Total={total_records}, "
        f"Vulnerable={vulnerable_exposure_pct:.2f}%, "
        f"Secured={secured_exposure_pct:.2f}%, "
        f"Reduction={risk_reduction_pct:.2f}%"
    )
    
    return {
        'total_records': total_records,
        'vulnerable_accessible': vulnerable_accessible,
        'secured_accessible': secured_accessible,
        'vulnerable_exposure_pct': vulnerable_exposure_pct,
        'secured_exposure_pct': secured_exposure_pct,
        'risk_reduction_pct': risk_reduction_pct
    }
