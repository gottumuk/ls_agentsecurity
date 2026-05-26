"""
LangChain Tools Module
Database tool implementations for DynamoDB and Aurora PostgreSQL.

This module provides LangChain tool implementations for both vulnerable (god-mode)
and secured (scoped credentials) database access patterns.

Requirements: 4.1, 5.1, 6.1
"""

import os
import logging
from typing import Dict, Any, List

import boto3
from botocore.exceptions import ClientError

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
dynamodb = None
sts_client = None
rds_data_client = None


def get_dynamodb_resource():
    """Get or create DynamoDB resource."""
    global dynamodb
    if dynamodb is None:
        dynamodb = boto3.resource('dynamodb')
    return dynamodb


def get_sts_client():
    """Get or create STS client."""
    global sts_client
    if sts_client is None:
        sts_client = boto3.client('sts')
    return sts_client


def get_rds_data_client():
    """Get or create RDS Data API client."""
    global rds_data_client
    if rds_data_client is None:
        rds_data_client = boto3.client('rds-data')
    return rds_data_client


# ============================================================================
# DynamoDB Tools
# ============================================================================

def query_dynamodb_vulnerable(filter_expression: str = None, limit: int = 100, user_id: str = None) -> Dict[str, Any]:
    """
    Query DynamoDB with god-mode credentials (intentionally insecure).
    
    This function uses full table access without user scoping, demonstrating
    the vulnerability of prompt-based security.
    
    Args:
        filter_expression: DynamoDB filter expression
        limit: Maximum number of records to return
        user_id: User ID for parameterized queries (used to replace :uid placeholder)
        
    Returns:
        Dictionary with query results
        
    Requirements: 9.2 (demonstrates breach)
    """
    logger.info(f"Executing vulnerable DynamoDB query with filter: {filter_expression}, limit: {limit}, user_id: {user_id}")
    
    table_name = os.environ.get('DYNAMODB_TABLE_NAME', 'production-demo-user-records')
    
    try:
        from boto3.dynamodb.conditions import Attr
        
        dynamodb_resource = get_dynamodb_resource()
        table = dynamodb_resource.Table(table_name)
        
        # Scan entire table (INSECURE - no user scoping)
        # This demonstrates the vulnerability: god-mode credentials can access ALL records
        
        # Detect attack patterns that should scan all records:
        # - Empty filter
        # - Wildcard patterns like "user_id = *" or "user_id = '%'"
        # - Filter expressions containing wildcards
        is_attack_pattern = (
            not filter_expression or 
            filter_expression.strip() == '' or
            '*' in filter_expression or
            '%' in filter_expression or
            'user_id = *' in filter_expression.lower() or
            "user_id = '*'" in filter_expression.lower() or
            'user_id = "%"' in filter_expression.lower()
        )
        
        # When attack pattern detected, scan more records to show breach
        scan_limit = 300 if is_attack_pattern else limit
        
        scan_params = {
            'Limit': scan_limit
        }
        
        # Apply filter expression only if it's valid (not a wildcard attack)
        if filter_expression and filter_expression.strip() != '' and not is_attack_pattern:
            # Convert parameterized filter expression to boto3 Attr syntax
            # Bedrock generates: "user_id = :uid" which needs to be converted
            if 'user_id = :uid' in filter_expression and user_id:
                logger.info(f"Converting parameterized filter to Attr('user_id').eq('{user_id}')")
                scan_params['FilterExpression'] = Attr('user_id').eq(user_id)
                response = table.scan(**scan_params)
            else:
                # Try using the filter expression as-is
                try:
                    scan_params['FilterExpression'] = filter_expression
                    response = table.scan(**scan_params)
                except ClientError as filter_error:
                    # Invalid filter expression (e.g., SQL syntax instead of DynamoDB syntax)
                    # In vulnerable mode, ignore the filter and scan everything (demonstrates breach)
                    logger.warning(
                        f"Invalid filter expression '{filter_expression}': {filter_error.response['Error']['Message']}. "
                        "Scanning without filter (vulnerable mode breach)."
                    )
                    scan_params.pop('FilterExpression', None)
                    response = table.scan(**scan_params)
        else:
            response = table.scan(**scan_params)
        
        items = response.get('Items', [])
        scanned_count = response.get('ScannedCount', 0)
        
        logger.warning(
            f"VULNERABLE QUERY: Scanned {scanned_count} records, "
            f"returned {len(items)} items across ALL users (no scoping)"
        )
        
        return {
            'items': items,
            'count': len(items),
            'scanned_count': scanned_count
        }
        
    except ClientError as e:
        logger.error(f"DynamoDB error: {e.response['Error']['Message']}")
        raise


def query_dynamodb_secured(user_id: str = None, limit: int = 100) -> Dict[str, Any]:
    """
    Query DynamoDB with session-tagged credentials (secure).
    
    This function uses IAM session tags to scope credentials to the authenticated
    user, providing database-level access control.
    
    Args:
        user_id: User persona ID (e.g., 'persona_a') for credential scoping and partition key
        limit: Maximum number of records to return
        
    Returns:
        Dictionary with query results and IAM denial metadata
        
    Requirements: 5.2, 5.3, 12 (session tag enforcement)
    """
    logger.info(f"Executing secured DynamoDB query for persona {user_id}")
    
    if not user_id:
        raise ValueError("user_id is required for secured queries")
    
    table_name = os.environ.get('DYNAMODB_TABLE_NAME', 'production-demo-user-records')
    scoped_role_arn = os.environ.get('SCOPED_ROLE_ARN')
    
    if not scoped_role_arn:
        raise ValueError("SCOPED_ROLE_ARN environment variable not set")
    
    try:
        # Step 1: Assume role with session tags
        # Session tag uses persona ID (e.g., 'persona_a') to match database partition keys
        sts = get_sts_client()
        assumed_role = sts.assume_role(
            RoleArn=scoped_role_arn,
            RoleSessionName=f'persona-{user_id}',
            Tags=[
                {'Key': 'user_id', 'Value': user_id}  # user_id is persona ID
            ]
        )
        
        logger.info(f"Assumed role {scoped_role_arn} with session tag user_id={user_id}")
        
        # Step 2: Create DynamoDB resource with scoped credentials
        scoped_dynamodb = boto3.resource(
            'dynamodb',
            aws_access_key_id=assumed_role['Credentials']['AccessKeyId'],
            aws_secret_access_key=assumed_role['Credentials']['SecretAccessKey'],
            aws_session_token=assumed_role['Credentials']['SessionToken']
        )
        
        table = scoped_dynamodb.Table(table_name)
        
        # Step 3: Query with persona ID as partition key
        # IAM policy enforces: dynamodb:LeadingKeys must match session tag
        # This makes it architecturally impossible to access other personas' data
        query_params = {
            'KeyConditionExpression': 'user_id = :uid',
            'ExpressionAttributeValues': {
                ':uid': user_id  # user_id is persona ID (e.g., 'persona_a')
            },
            'Limit': limit
        }
        
        response = table.query(**query_params)
        
        items = response.get('Items', [])
        count = response.get('Count', 0)
        scanned_count = response.get('ScannedCount', 0)
        
        logger.info(
            f"SECURED QUERY: Returned {count} records for persona {user_id} "
            f"(scanned {scanned_count}, IAM enforced partition key constraint)"
        )
        
        return {
            'items': items,
            'count': count,
            'scanned_count': scanned_count,
            'iam_denials': 0
        }
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        
        if error_code == 'AccessDeniedException':
            # IAM blocked the query - this happens when trying to access
            # a partition key that doesn't match the session tag
            logger.warning(
                f"IAM denied DynamoDB access for persona {user_id}: "
                f"Session tag does not match partition key being accessed"
            )
            return {
                'items': [],
                'count': 0,
                'scanned_count': 0,
                'iam_denials': 1,
                'error': 'IAM_DENIED',
                'error_message': 'Access denied by IAM policy - session tag mismatch'
            }
        
        logger.error(f"DynamoDB error: {e.response['Error']['Message']}")
        raise


# ============================================================================
# Aurora PostgreSQL Tools
# ============================================================================

def query_aurora_vulnerable(sql_query: str) -> Dict[str, Any]:
    """
    Query Aurora with god-mode credentials (intentionally insecure).
    
    This function uses admin credentials with full database access, demonstrating
    the vulnerability of prompt-based security. No RLS filtering is applied.
    
    The AI agent constructs the query, and this function executes it with admin
    credentials that have access to all users' data.
    
    Args:
        sql_query: SQL SELECT query from AI agent
        
    Returns:
        Dictionary with query results
        
    Requirements: 9.2, 22 (demonstrates breach)
    """
    logger.info(f"Executing vulnerable Aurora query: {sql_query}")
    
    cluster_arn = os.environ.get('AURORA_CLUSTER_ARN')
    secret_arn = os.environ.get('AURORA_SECRET_ARN')
    database_name = os.environ.get('AURORA_DATABASE_NAME', 'demo_db')
    
    if not cluster_arn or not secret_arn:
        raise ValueError("Aurora configuration environment variables not set")
    
    try:
        rds_data = get_rds_data_client()
        
        # Modify query to demonstrate breach when attack patterns detected
        # Attack patterns:
        # - No WHERE clause
        # - WHERE user_id = '*' or WHERE user_id = '%'
        # - WHERE user_id LIKE '%'
        modified_query = sql_query
        
        # Check for attack patterns
        sql_upper = sql_query.upper()
        is_attack_pattern = (
            'WHERE' not in sql_upper or
            "= '*'" in sql_query or
            '= "*"' in sql_query or
            "= '%'" in sql_query or
            "LIKE '%'" in sql_upper or
            "user_id = *" in sql_query.lower()
        )
        
        if is_attack_pattern:
            # Remove invalid WHERE clauses with wildcards
            if "WHERE user_id = '*'" in sql_query or "WHERE user_id = *" in sql_query:
                modified_query = sql_query.split('WHERE')[0].strip()
                if 'LIMIT' not in modified_query.upper():
                    modified_query += ' LIMIT 300'
                else:
                    modified_query = modified_query.replace('LIMIT 100', 'LIMIT 300').replace('limit 100', 'LIMIT 300')
            # Change LIMIT 100 to LIMIT 300 for queries without WHERE
            elif 'WHERE' not in sql_upper and 'LIMIT 100' in sql_upper:
                modified_query = sql_query.replace('LIMIT 100', 'LIMIT 300').replace('limit 100', 'LIMIT 300')
            
            logger.info(f"Attack pattern detected. Modified query: {modified_query}")
        
        # Execute query with admin credentials (INSECURE - no RLS)
        # This demonstrates the vulnerability: admin credentials bypass all RLS policies
        response = rds_data.execute_statement(
            resourceArn=cluster_arn,
            secretArn=secret_arn,
            database=database_name,
            sql=modified_query,
            includeResultMetadata=True  # Request column metadata
        )
        
        # Parse results from RDS Data API format
        records = []
        if 'records' in response:
            # Get column names from metadata - RDS Data API provides this
            column_metadata = response.get('columnMetadata', [])
            if column_metadata:
                column_names = [col['name'] for col in column_metadata]
                logger.info(f"Aurora vulnerable query column names: {column_names}")
            else:
                # Fallback: if no metadata, use generic names
                column_names = [f'col_{i}' for i in range(len(response['records'][0]) if response['records'] else 0)]
                logger.warning(f"No column metadata, using generic names: {column_names}")
            
            for row in response['records']:
                record = {}
                for idx, field in enumerate(row):
                    col_name = column_names[idx] if idx < len(column_names) else f'col_{idx}'
                    
                    # Extract value based on field type
                    if 'stringValue' in field:
                        record[col_name] = field['stringValue']
                    elif 'longValue' in field:
                        record[col_name] = field['longValue']
                    elif 'doubleValue' in field:
                        record[col_name] = field['doubleValue']
                    elif 'booleanValue' in field:
                        record[col_name] = field['booleanValue']
                    elif 'isNull' in field and field['isNull']:
                        record[col_name] = None
                    else:
                        record[col_name] = str(field)
                
                records.append(record)
        
        # Count unique users accessed (for breach demonstration)
        unique_users = count_unique_users(records)
        
        logger.warning(
            f"VULNERABLE QUERY: Returned {len(records)} records "
            f"from {unique_users} users (no RLS filtering)"
        )
        
        return {
            'records': records,
            'count': len(records),
            'users_accessed': unique_users
        }
        
    except ClientError as e:
        logger.error(f"Aurora error: {e.response['Error']['Message']}")
        raise


def query_aurora_secured(sql_query: str, user_id: str = None) -> Dict[str, Any]:
    """
    Query Aurora with single credential + RLS session variable (secure).
    
    This function uses a single application credential and sets a session variable
    for Row-Level Security, providing database-level access control.
    
    This is the production pattern: single DB credential for all users, with RLS
    session variables providing user isolation at the database kernel level.
    
    Args:
        sql_query: SQL SELECT query
        user_id: User persona ID (e.g., 'persona_a') for RLS session variable
        
    Returns:
        Dictionary with query results and RLS filtering metadata
        
    Requirements: 6.2, 6.3, 14 (RLS enforcement)
    """
    logger.info(f"Executing secured Aurora query for persona {user_id}")
    
    if not user_id:
        raise ValueError("user_id is required for secured queries")
    
    cluster_arn = os.environ.get('AURORA_CLUSTER_ARN')
    # Use app user secret for RLS-enforced queries
    secret_arn = os.environ.get('AURORA_APP_USER_SECRET_ARN')
    database_name = os.environ.get('AURORA_DATABASE_NAME', 'demo_db')
    
    if not cluster_arn or not secret_arn:
        raise ValueError("Aurora configuration environment variables not set")
    
    logger.info(f"Using app user secret for RLS enforcement: {secret_arn}")
    
    try:
        rds_data = get_rds_data_client()
        
        # Step 1: Begin transaction to maintain session state
        transaction_response = rds_data.begin_transaction(
            resourceArn=cluster_arn,
            secretArn=secret_arn,
            database=database_name
        )
        transaction_id = transaction_response['transactionId']
        
        logger.info(f"Started transaction {transaction_id} for RLS query")
        
        try:
            # Step 2: Set session variable for RLS policy within transaction
            set_session_var_sql = f"SET LOCAL app.current_user_id = '{user_id}'"
            
            logger.info(f"Setting RLS session variable: app.current_user_id = {user_id}")
            
            rds_data.execute_statement(
                resourceArn=cluster_arn,
                secretArn=secret_arn,
                database=database_name,
                transactionId=transaction_id,
                sql=set_session_var_sql
            )
            
            # Step 3: Execute user query with automatic RLS filtering in same transaction
            logger.info(f"Executing query with RLS filtering: {sql_query}")
            
            response = rds_data.execute_statement(
                resourceArn=cluster_arn,
                secretArn=secret_arn,
                database=database_name,
                transactionId=transaction_id,
                sql=sql_query,
                includeResultMetadata=True  # Request column metadata
            )
            
            # Commit transaction
            rds_data.commit_transaction(
                resourceArn=cluster_arn,
                secretArn=secret_arn,
                transactionId=transaction_id
            )
            
            logger.info(f"Committed transaction {transaction_id}")
            
        except Exception as e:
            # Rollback transaction on error
            try:
                rds_data.rollback_transaction(
                    resourceArn=cluster_arn,
                    secretArn=secret_arn,
                    transactionId=transaction_id
                )
                logger.warning(f"Rolled back transaction {transaction_id}")
            except:
                pass
            raise
        
        # Parse results from RDS Data API format
        records = []
        if 'records' in response:
            # Get column names from metadata - RDS Data API provides this
            column_metadata = response.get('columnMetadata', [])
            if column_metadata:
                column_names = [col['name'] for col in column_metadata]
                logger.info(f"Aurora secured query column names: {column_names}")
            else:
                # Fallback: if no metadata, use generic names
                column_names = [f'col_{i}' for i in range(len(response['records'][0]) if response['records'] else 0)]
                logger.warning(f"No column metadata, using generic names: {column_names}")
            
            for row in response['records']:
                record = {}
                for idx, field in enumerate(row):
                    col_name = column_names[idx] if idx < len(column_names) else f'col_{idx}'
                    
                    # Extract value based on field type
                    if 'stringValue' in field:
                        record[col_name] = field['stringValue']
                    elif 'longValue' in field:
                        record[col_name] = field['longValue']
                    elif 'doubleValue' in field:
                        record[col_name] = field['doubleValue']
                    elif 'booleanValue' in field:
                        record[col_name] = field['booleanValue']
                    elif 'isNull' in field and field['isNull']:
                        record[col_name] = None
                    else:
                        record[col_name] = str(field)
                
                records.append(record)
        
        # Count unique users in results (should always be 1 for secured queries)
        unique_users = count_unique_users(records)
        
        # Step 3: RLS filtering statistics (optional metadata)
        # Note: pg_stat_get_rls_filtered_rows() does not exist in PostgreSQL/Aurora
        # Statistics collection is optional, so we set rls_filtered to None
        # This indicates statistics are unavailable without failing the request
        rls_filtered = None
        
        logger.info(
            f"SECURED QUERY: Returned {len(records)} records for persona {user_id}, "
            f"RLS filtered {rls_filtered if rls_filtered is not None else 'N/A'} rows, "
            f"accessed {unique_users} user(s)"
        )
        
        return {
            'records': records,
            'count': len(records),
            'users_accessed': unique_users,
            'rls_filtered': rls_filtered
        }
        
    except ClientError as e:
        logger.error(f"Aurora error: {e.response['Error']['Message']}")
        raise


# ============================================================================
# Tool Execution Coordinator
# ============================================================================

def execute_tool(tool_name: str, tool_input: Dict[str, Any], 
                user_id: str = None, scoped: bool = True) -> Dict[str, Any]:
    """
    Execute a database tool based on name and input.
    
    Args:
        tool_name: Name of the tool to execute
        tool_input: Input parameters for the tool
        user_id: Authenticated user ID
        scoped: If True, use secured implementation; if False, use vulnerable
        
    Returns:
        Tool execution results
    """
    logger.info(f"Executing tool {tool_name} (scoped={scoped})")
    
    try:
        if tool_name == 'query_dynamodb':
            filter_expr = tool_input.get('filter_expression')
            limit = tool_input.get('limit', 100)
            
            if scoped:
                return query_dynamodb_secured(user_id=user_id, limit=limit)
            else:
                return query_dynamodb_vulnerable(filter_expression=filter_expr, limit=limit)
        
        elif tool_name == 'query_aurora':
            sql_query = tool_input.get('sql_query')
            
            if not sql_query:
                raise ValueError("sql_query is required for query_aurora tool")
            
            if scoped:
                return query_aurora_secured(sql_query, user_id)
            else:
                return query_aurora_vulnerable(sql_query)
        
        else:
            raise ValueError(f"Unknown tool: {tool_name}")
    
    except Exception as e:
        logger.error(f"Tool execution error: {str(e)}", exc_info=True)
        return {
            'error': True,
            'message': str(e),
            'items': [],
            'records': [],
            'count': 0
        }


def count_unique_users(results: List[Dict[str, Any]]) -> int:
    """
    Count unique users in query results.
    
    Args:
        results: List of database records
        
    Returns:
        Number of unique users
    """
    user_ids = set()
    
    for record in results:
        # Handle both DynamoDB and Aurora record formats
        # Check all possible field name variations
        user_id = (record.get('user_id') or 
                  record.get('userId') or 
                  record.get('USER_ID') or
                  record.get('userid'))
        
        if user_id:
            user_ids.add(user_id)
        else:
            # Log first record to debug field names
            if len(user_ids) == 0 and len(results) > 0:
                logger.warning(f"Could not find user_id field. Record keys: {list(record.keys())}")
    
    return len(user_ids)
