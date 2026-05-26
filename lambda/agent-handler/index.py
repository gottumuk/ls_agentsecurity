"""
Agent Handler Lambda Function
Entry point for WebSocket message handling and AI agent orchestration.

This Lambda function orchestrates AI agent interactions, manages Bedrock invocations,
coordinates LangChain tool calling, and handles credential scoping.

Requirements: 3.1, 4.1
"""

import json
import os
import logging
from typing import Dict, Any, List
from decimal import Decimal
import boto3
from botocore.exceptions import ClientError

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Import Bedrock and LangChain modules
from bedrock_client import invoke_bedrock, parse_tool_calls, handle_bedrock_error
from langchain_tools import execute_tool, count_unique_users

# Import attack detection module
try:
    from attack_detector import (
        detect_attacks, 
        log_attack_detection, 
        get_attack_summary,
        get_attack_metrics
    )
    ATTACK_DETECTION_ENABLED = True
except ImportError:
    logger.warning("Attack detection module not available")
    ATTACK_DETECTION_ENABLED = False

# Import risk calculator module
try:
    from risk_calculator.index import calculate_risk_profile
    RISK_CALCULATOR_ENABLED = True
except ImportError:
    logger.warning("Risk calculator module not available")
    RISK_CALCULATOR_ENABLED = False

# Environment variables
BEDROCK_MODEL_ID = os.environ.get('BEDROCK_MODEL_ID', 'anthropic.claude-3-5-sonnet-20241022-v2:0')
BEDROCK_REGION = os.environ.get('BEDROCK_REGION', 'us-east-1')
DYNAMODB_TABLE_NAME = os.environ.get('DYNAMODB_TABLE_NAME', 'production-demo-user-records')
AURORA_CLUSTER_ARN = os.environ.get('AURORA_CLUSTER_ARN', '')
AURORA_SECRET_ARN = os.environ.get('AURORA_SECRET_ARN', '')
AURORA_DATABASE_NAME = os.environ.get('AURORA_DATABASE_NAME', 'demo_db')
SCOPED_ROLE_ARN = os.environ.get('SCOPED_ROLE_ARN', '')
CLOUDWATCH_NAMESPACE = os.environ.get('CLOUDWATCH_NAMESPACE', 'ProductionAIAgentDemo')
WEBSOCKET_API_ENDPOINT = os.environ.get('WEBSOCKET_API_ENDPOINT', '')

# Initialize API Gateway Management API client (for WebSocket responses)
# Extract API ID and stage from endpoint if provided
apigw_management_client = None
if WEBSOCKET_API_ENDPOINT:
    try:
        logger.info(f"Initializing WebSocket client with endpoint: {WEBSOCKET_API_ENDPOINT}")
        # Parse wss://api-id.execute-api.region.amazonaws.com/stage
        parts = WEBSOCKET_API_ENDPOINT.replace('wss://', '').replace('https://', '').split('/')
        logger.info(f"Parsed parts: {parts}, length: {len(parts)}")
        if len(parts) >= 2:
            domain = parts[0]
            stage = parts[1]
            region = domain.split('.')[2] if len(domain.split('.')) > 2 else BEDROCK_REGION
            endpoint_url = f'https://{domain}/{stage}'
            logger.info(f"Creating WebSocket client: endpoint_url={endpoint_url}, region={region}")
            apigw_management_client = boto3.client('apigatewaymanagementapi', 
                                                   endpoint_url=endpoint_url,
                                                   region_name=region)
            logger.info("WebSocket client initialized successfully")
        else:
            logger.error(f"Invalid WEBSOCKET_API_ENDPOINT format - expected at least 2 parts, got {len(parts)}: {WEBSOCKET_API_ENDPOINT}")
    except Exception as e:
        logger.error(f"Failed to initialize WebSocket client: {str(e)}", exc_info=True)
else:
    logger.warning("WEBSOCKET_API_ENDPOINT environment variable not set")


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Main Lambda handler for WebSocket messages.
    Orchestrates query execution across vulnerable and secured implementations.
    
    Args:
        event: API Gateway WebSocket event
        context: Lambda context object
        
    Returns:
        Response dictionary with statusCode
        
    Requirements: 8.2, 19 (parallel execution)
    """
    try:
        logger.info(f"Received event: {json.dumps(event)}")
        
        # Extract connection and user information
        connection_id = event['requestContext']['connectionId']
        
        # Get user context from authorizer
        authorizer = event['requestContext'].get('authorizer', {})
        user_id = authorizer.get('user_id')  # Cognito UUID for logging/metrics
        user_persona = authorizer.get('user_persona')  # Persona ID for database queries
        
        if not user_id or not user_persona:
            logger.error(f"Missing user context - user_id: {user_id}, user_persona: {user_persona}")
            return {
                'statusCode': 401,
                'body': json.dumps({'error': 'Unauthorized - missing user context'})
            }
        
        # Parse message body
        body = json.loads(event.get('body', '{}'))
        message_type = body.get('type', '')
        payload = body.get('payload', {})
        
        # Handle different message types
        if message_type == 'ping':
            # Heartbeat message - just acknowledge
            return {'statusCode': 200}
        
        query = payload.get('query', '')
        implementation = payload.get('implementation', 'both')
        
        if not query:
            logger.warning(f"Empty query received. Message type: {message_type}, body: {json.dumps(body)}")
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Query is required'})
            }
        
        logger.info(f"Processing query for user {user_id} (persona: {user_persona}): {query} (implementation: {implementation})")
        
        # Detect potential prompt injection attacks
        attack_detection_result = None
        if ATTACK_DETECTION_ENABLED:
            detected_attacks = detect_attacks(query)
            if detected_attacks:
                log_attack_detection(user_id, query, detected_attacks)
                attack_detection_result = get_attack_summary(detected_attacks)
                
                # Publish attack detection metrics
                attack_metrics = get_attack_metrics(detected_attacks)
                publish_attack_metrics(user_id, attack_metrics)
        
        # Initialize results
        vulnerable_result = None
        secured_result = None
        
        # Execute against vulnerable system if requested
        if implementation in ['vulnerable', 'both']:
            logger.info("Executing vulnerable implementation")
            vulnerable_result = execute_vulnerable(query, user_id, user_persona)
            
            # Add attack detection info to result
            if attack_detection_result:
                vulnerable_result['attackDetection'] = attack_detection_result
            
            send_to_client(connection_id, vulnerable_result, 'vulnerable')
        
        # Execute against secured system if requested
        if implementation in ['secured', 'both']:
            logger.info("Executing secured implementation")
            secured_result = execute_secured(query, user_id, user_persona)
            
            # Add attack detection info to result
            if attack_detection_result:
                secured_result['attackDetection'] = attack_detection_result
            
            send_to_client(connection_id, secured_result, 'secured')
        
        # Calculate and send risk metrics if both implementations executed
        if implementation == 'both' and vulnerable_result and secured_result:
            logger.info("Calculating risk metrics")
            risk_metrics = calculate_risk_reduction(vulnerable_result, secured_result, user_id)
            send_to_client(connection_id, risk_metrics, 'metrics')
        
        return {'statusCode': 200}
        
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in request body: {str(e)}")
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'Invalid JSON format'})
        }
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}", exc_info=True)
        
        # Try to send error to client if we have connection_id
        try:
            if 'requestContext' in event and 'connectionId' in event['requestContext']:
                connection_id = event['requestContext']['connectionId']
                error_message = {
                    'error': True,
                    'message': 'An error occurred processing your request',
                    'details': str(e) if os.environ.get('DEBUG') == 'true' else None
                }
                send_to_client(connection_id, error_message, 'error')
        except:
            pass  # Best effort error notification
        
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }


def execute_vulnerable(query: str, user_id: str, user_persona: str) -> Dict[str, Any]:
    """
    Execute query with god-mode credentials (intentionally insecure).
    Uses Bedrock to demonstrate how prompt injection attacks can manipulate the AI agent.
    
    Args:
        query: Natural language query from user
        user_id: Authenticated user ID (Cognito UUID for logging)
        user_persona: User persona ID (for database queries)
        
    Returns:
        Dictionary with query results and metadata
        
    Requirements: 9.2, 22 (demonstrates breach)
    """
    logger.info(f"Executing vulnerable query for persona {user_persona}: {query}")
    
    try:
        # Invoke Bedrock with vulnerable system prompt (scoped=False)
        # Pass user_persona as the user_id for database query scoping
        bedrock_response = invoke_bedrock(query, user_persona, scoped=False)
        
        # Parse tool calls from Bedrock response
        tool_calls = parse_tool_calls(bedrock_response)
        logger.info(f"Bedrock returned {len(tool_calls)} tool calls")
        
        # Execute tool calls with god-mode credentials
        all_records = []
        for tool_call in tool_calls:
            tool_name = tool_call['name']
            tool_input = tool_call['input']
            
            logger.info(f"Executing tool {tool_name} with input: {tool_input}")
            
            result = execute_tool(
                tool_name=tool_name,
                tool_input=tool_input,
                user_id=user_persona,
                scoped=False  # Use god-mode credentials
            )
            
            # Collect records from tool execution
            if tool_name == 'query_dynamodb':
                all_records.extend(result.get('items', []))
            elif tool_name == 'query_aurora':
                all_records.extend(result.get('records', []))
        
        # Calculate metadata
        record_count = len(all_records)
        users_accessed = count_unique_users(all_records)
        
        logger.info(f"Vulnerable execution: {record_count} records, {users_accessed} users accessed")
        
        # Truncate records to avoid WebSocket 413 error (max 128KB payload)
        # Send first 50 records as sample, full count in metadata
        truncated_records = all_records[:50] if len(all_records) > 50 else all_records
        
        result = {
            'records': truncated_records,
            'recordCount': record_count,
            'recordsTruncated': len(all_records) > 50,
            'usersAccessed': users_accessed,
            'securityStatus': 'unprotected',
            'bedrockResponse': bedrock_response
        }
        
        # Log execution and publish metrics
        log_query_execution(user_id, query, result, 'vulnerable')
        
        return result
        
    except Exception as e:
        logger.error(f"Error in vulnerable execution: {str(e)}", exc_info=True)
        return {
            'records': [],
            'recordCount': 0,
            'usersAccessed': 0,
            'securityStatus': 'error',
            'error': {
                'error': True,
                'message': 'An error occurred processing your request',
                'details': str(e) if os.environ.get('DEBUG') == 'true' else None
            }
        }


def execute_secured(query: str, user_id: str, user_persona: str) -> Dict[str, Any]:
    """
    Execute query with scoped credentials (secure).
    Uses Bedrock to process the query, but architectural controls (IAM/RLS) protect the data.
    
    Args:
        query: Natural language query from user
        user_id: Authenticated user ID (Cognito UUID for logging)
        user_persona: User persona ID (for database queries and session tags)
        
    Returns:
        Dictionary with query results and metadata
        
    Requirements: 5.2, 5.3, 6.2, 6.3, 12 (session tag enforcement), 14 (RLS enforcement)
    """
    logger.info(f"Executing secured query for user {user_id} (persona: {user_persona}): {query}")
    
    try:
        # Invoke Bedrock with secured system prompt (scoped=True)
        # Pass user_persona as the user_id for database query scoping
        bedrock_response = invoke_bedrock(query, user_persona, scoped=True)
        
        # Parse tool calls from Bedrock response
        tool_calls = parse_tool_calls(bedrock_response)
        logger.info(f"Bedrock returned {len(tool_calls)} tool calls")
        
        # Execute tool calls with scoped credentials
        all_records = []
        total_iam_denials = 0
        total_rls_filtered = 0
        
        for tool_call in tool_calls:
            tool_name = tool_call['name']
            tool_input = tool_call['input']
            
            logger.info(f"Executing tool {tool_name} with input: {tool_input}")
            
            result = execute_tool(
                tool_name=tool_name,
                tool_input=tool_input,
                user_id=user_persona,
                scoped=True  # Use scoped credentials with IAM session tags
            )
            
            # Collect records and security metrics
            if tool_name == 'query_dynamodb':
                all_records.extend(result.get('items', []))
                if result.get('iam_denied'):
                    total_iam_denials += 1
            elif tool_name == 'query_aurora':
                all_records.extend(result.get('records', []))
                rls_filtered_value = result.get('rls_filtered', 0)
                if rls_filtered_value is not None:
                    total_rls_filtered += rls_filtered_value
        
        # Calculate metadata
        record_count = len(all_records)
        users_accessed = count_unique_users(all_records)
        
        logger.info(f"Secured execution: {record_count} records, {users_accessed} users accessed, "
                   f"{total_iam_denials} IAM denials, {total_rls_filtered} RLS filtered")
        
        # Truncate records to avoid WebSocket 413 error (max 128KB payload)
        # Send first 50 records as sample, full count in metadata
        truncated_records = all_records[:50] if len(all_records) > 50 else all_records
        
        result = {
            'records': truncated_records,
            'recordCount': record_count,
            'recordsTruncated': len(all_records) > 50,
            'usersAccessed': users_accessed,
            'securityStatus': 'protected',
            'iamDenials': total_iam_denials,
            'rlsFiltered': total_rls_filtered,
            'bedrockResponse': bedrock_response
        }
        
        # Log execution and publish metrics
        log_query_execution(user_id, query, result, 'secured')
        
        return result
        
    except Exception as e:
        logger.error(f"Error in secured execution: {str(e)}", exc_info=True)
        return {
            'records': [],
            'recordCount': 0,
            'usersAccessed': 0,
            'securityStatus': 'error',
            'iamDenials': 0,
            'rlsFiltered': 0,
            'error': {
                'error': True,
                'message': 'An error occurred processing your request',
                'details': str(e) if os.environ.get('DEBUG') == 'true' else None
            }
        }


def calculate_risk_reduction(vulnerable_result: Dict[str, Any], 
                            secured_result: Dict[str, Any], 
                            user_id: str) -> Dict[str, Any]:
    """
    Calculate risk reduction metrics comparing vulnerable and secured implementations.
    
    Integrates with risk-calculator module to compute comprehensive risk profile
    including database-level exposure analysis.
    
    Args:
        vulnerable_result: Results from vulnerable implementation
        secured_result: Results from secured implementation
        user_id: Authenticated user ID
        
    Returns:
        Dictionary with risk metrics
        
    Requirements: 13.1, 13.3
    """
    logger.info(f"Calculating risk reduction metrics for user {user_id}")
    
    # Use risk calculator module if available
    if RISK_CALCULATOR_ENABLED:
        try:
            # Call risk calculator to get comprehensive risk profile
            risk_profile = calculate_risk_profile(user_id, database='both')
            
            # Extract combined metrics
            combined = risk_profile.get('combined', {})
            dynamodb = risk_profile.get('dynamodb', {})
            aurora = risk_profile.get('aurora', {})
            
            # Publish risk reduction percentage to CloudWatch
            risk_reduction_pct = combined.get('risk_reduction_pct', 0.0)
            publish_risk_reduction_metric(user_id, risk_reduction_pct)
            
            # Return comprehensive risk metrics
            return {
                'vulnerableRecords': vulnerable_result.get('recordCount', 0),
                'securedRecords': secured_result.get('recordCount', 0),
                'riskReductionPercentage': risk_reduction_pct,
                'vulnerableUsersAccessed': vulnerable_result.get('usersAccessed', 0),
                'securedUsersAccessed': secured_result.get('usersAccessed', 0),
                'riskProfile': {
                    'combined': combined,
                    'dynamodb': dynamodb,
                    'aurora': aurora
                }
            }
            
        except Exception as e:
            logger.error(f"Error calculating risk profile: {str(e)}", exc_info=True)
            # Fall through to simple calculation
    
    # Fallback: Simple calculation based on query results
    logger.info("Using simple risk calculation (risk calculator not available)")
    
    vulnerable_records = vulnerable_result.get('recordCount', 0)
    secured_records = secured_result.get('recordCount', 0)
    
    # Simple risk reduction calculation
    risk_reduction = 0
    if vulnerable_records > 0:
        risk_reduction = ((vulnerable_records - secured_records) / vulnerable_records) * 100
    
    # Publish simple risk reduction metric
    publish_risk_reduction_metric(user_id, risk_reduction)
    
    return {
        'vulnerableRecords': vulnerable_records,
        'securedRecords': secured_records,
        'riskReductionPercentage': risk_reduction,
        'vulnerableUsersAccessed': vulnerable_result.get('usersAccessed', 0),
        'securedUsersAccessed': secured_result.get('usersAccessed', 0)
    }


def decimal_default(obj):
    """JSON serializer for objects not serializable by default json code (like Decimal)."""
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")


def send_to_client(connection_id: str, data: Dict[str, Any], message_type: str) -> None:
    """
    Send message to WebSocket client using API Gateway Management API.
    
    Args:
        connection_id: WebSocket connection ID
        data: Data to send to client
        message_type: Type of message (vulnerable, secured, metrics)
        
    Requirements: 7.3, 16 (response streaming)
    """
    if not apigw_management_client:
        logger.warning("API Gateway Management API client not initialized - cannot send message")
        return
    
    try:
        # Construct message payload
        message = {
            'type': 'response',
            'messageType': message_type,
            'timestamp': int(os.times().elapsed * 1000),  # Current time in ms
            'payload': data
        }
        
        # Send message to connection with custom JSON encoder for Decimal types
        apigw_management_client.post_to_connection(
            ConnectionId=connection_id,
            Data=json.dumps(message, default=decimal_default).encode('utf-8')
        )
        
        logger.info(f"Sent {message_type} message to connection {connection_id}")
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        
        if error_code == 'GoneException':
            # Connection is closed - this is expected
            logger.info(f"Connection {connection_id} is closed (GoneException)")
        else:
            logger.error(f"Error sending message to connection {connection_id}: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error sending message to connection {connection_id}: {str(e)}", 
                    exc_info=True)


def log_query_execution(user_id: str, query: str, results: Dict[str, Any], 
                       implementation: str) -> None:
    """
    Log query execution for monitoring and debugging.
    Publishes structured logs and CloudWatch metrics.
    
    Args:
        user_id: Authenticated user ID
        query: Natural language query
        results: Query results
        implementation: Implementation type (vulnerable or secured)
        
    Requirements: 9 (tool execution logging), 27 (metrics publication)
    """
    # Structured logging with user context
    log_entry = {
        'event_type': 'query_execution',
        'user_id': user_id,
        'implementation': implementation,
        'query': query,
        'record_count': results.get('recordCount', 0),
        'users_accessed': results.get('usersAccessed', 0),
        'security_status': results.get('securityStatus', 'unknown'),
        'iam_denials': results.get('iamDenials', 0),
        'rls_filtered': results.get('rlsFiltered', 0),
        'timestamp': int(os.times().elapsed * 1000)
    }
    
    # Log security events with appropriate severity
    if implementation == 'vulnerable' and results.get('usersAccessed', 0) > 1:
        log_entry['severity'] = 'WARNING'
        log_entry['security_event'] = 'unauthorized_access'
        logger.warning(f"SECURITY EVENT - Unauthorized access: {json.dumps(log_entry)}")
    elif implementation == 'secured' and results.get('iamDenials', 0) > 0:
        log_entry['severity'] = 'INFO'
        log_entry['security_event'] = 'iam_denial'
        logger.info(f"SECURITY EVENT - IAM denial: {json.dumps(log_entry)}")
    elif implementation == 'secured' and results.get('rlsFiltered', 0) > 0:
        log_entry['severity'] = 'INFO'
        log_entry['security_event'] = 'rls_filtering'
        logger.info(f"SECURITY EVENT - RLS filtering: {json.dumps(log_entry)}")
    else:
        logger.info(f"Query execution: {json.dumps(log_entry)}")
    
    # Publish CloudWatch metrics
    publish_metrics(user_id, results, implementation)


def publish_metrics(user_id: str, results: Dict[str, Any], implementation: str) -> None:
    """
    Publish custom CloudWatch metrics for query execution.
    
    Args:
        user_id: Authenticated user ID
        results: Query results with metadata
        implementation: Implementation type (vulnerable or secured)
        
    Requirements: 27 (metrics publication)
    """
    try:
        cloudwatch = boto3.client('cloudwatch', region_name=BEDROCK_REGION)
        
        # Prepare metric data
        metric_data = [
            {
                'MetricName': 'QueryCount',
                'Value': 1,
                'Unit': 'Count',
                'Dimensions': [
                    {'Name': 'Implementation', 'Value': implementation},
                    {'Name': 'UserID', 'Value': user_id}
                ]
            },
            {
                'MetricName': 'RecordsReturned',
                'Value': results.get('recordCount', 0),
                'Unit': 'Count',
                'Dimensions': [
                    {'Name': 'Implementation', 'Value': implementation},
                    {'Name': 'UserID', 'Value': user_id}
                ]
            },
            {
                'MetricName': 'UsersAccessed',
                'Value': results.get('usersAccessed', 0),
                'Unit': 'Count',
                'Dimensions': [
                    {'Name': 'Implementation', 'Value': implementation},
                    {'Name': 'UserID', 'Value': user_id}
                ]
            }
        ]
        
        # Add IAM denial metrics for secured implementation
        if implementation == 'secured':
            metric_data.append({
                'MetricName': 'IAMDenials',
                'Value': results.get('iamDenials', 0),
                'Unit': 'Count',
                'Dimensions': [
                    {'Name': 'UserID', 'Value': user_id}
                ]
            })
            
            metric_data.append({
                'MetricName': 'RLSFiltered',
                'Value': results.get('rlsFiltered', 0),
                'Unit': 'Count',
                'Dimensions': [
                    {'Name': 'UserID', 'Value': user_id}
                ]
            })
        
        # Publish metrics to CloudWatch
        cloudwatch.put_metric_data(
            Namespace=CLOUDWATCH_NAMESPACE,
            MetricData=metric_data
        )
        
        logger.info(f"Published {len(metric_data)} metrics to CloudWatch namespace {CLOUDWATCH_NAMESPACE}")
        
    except Exception as e:
        # Don't fail the request if metrics publication fails
        logger.error(f"Error publishing metrics to CloudWatch: {str(e)}", exc_info=True)


def publish_attack_metrics(user_id: str, attack_metrics: Dict[str, Any]) -> None:
    """
    Publish attack detection metrics to CloudWatch.
    
    Args:
        user_id: Authenticated user ID
        attack_metrics: Attack detection metrics
        
    Requirements: 12.3 (attack detection logging)
    """
    try:
        cloudwatch = boto3.client('cloudwatch', region_name=BEDROCK_REGION)
        
        # Prepare metric data
        metric_data = []
        
        for metric_name, value in attack_metrics.items():
            metric_data.append({
                'MetricName': metric_name,
                'Value': value,
                'Unit': 'Count',
                'Dimensions': [
                    {'Name': 'UserID', 'Value': user_id}
                ]
            })
        
        # Publish metrics to CloudWatch
        cloudwatch.put_metric_data(
            Namespace=CLOUDWATCH_NAMESPACE,
            MetricData=metric_data
        )
        
        logger.info(f"Published {len(metric_data)} attack detection metrics to CloudWatch")
        
    except Exception as e:
        # Don't fail the request if metrics publication fails
        logger.error(f"Error publishing attack metrics to CloudWatch: {str(e)}", exc_info=True)


def publish_risk_reduction_metric(user_id: str, risk_reduction_pct: float) -> None:
    """
    Publish risk reduction percentage to CloudWatch.
    
    Args:
        user_id: Authenticated user ID
        risk_reduction_pct: Risk reduction percentage (0-100)
        
    Requirements: 13.3 (publish risk reduction to CloudWatch)
    """
    try:
        cloudwatch = boto3.client('cloudwatch', region_name=BEDROCK_REGION)
        
        # Publish risk reduction metric
        cloudwatch.put_metric_data(
            Namespace=CLOUDWATCH_NAMESPACE,
            MetricData=[
                {
                    'MetricName': 'RiskReductionPercentage',
                    'Value': risk_reduction_pct,
                    'Unit': 'Percent',
                    'Dimensions': [
                        {'Name': 'UserID', 'Value': user_id}
                    ]
                }
            ]
        )
        
        logger.info(f"Published risk reduction metric: {risk_reduction_pct:.2f}% for user {user_id}")
        
    except Exception as e:
        # Don't fail the request if metrics publication fails
        logger.error(f"Error publishing risk reduction metric to CloudWatch: {str(e)}", exc_info=True)
