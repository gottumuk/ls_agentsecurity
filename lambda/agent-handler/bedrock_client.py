"""
Bedrock Client Module
Handles Amazon Bedrock API interactions for AI agent functionality.

This module provides functions for invoking Bedrock models (Claude 3.5 Sonnet)
with tool definitions for database queries.

Requirements: 3.1, 3.2, 3.5
"""

import json
import os
import logging
import time
from typing import Dict, Any, List

import boto3
from botocore.exceptions import ClientError

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize Bedrock client
bedrock_runtime = None

# Retry configuration
MAX_RETRIES = 3
INITIAL_BACKOFF_SECONDS = 1
MAX_BACKOFF_SECONDS = 16


def get_bedrock_client():
    """Get or create Bedrock runtime client."""
    global bedrock_runtime
    if bedrock_runtime is None:
        region = os.environ.get('BEDROCK_REGION', 'us-east-1')
        bedrock_runtime = boto3.client('bedrock-runtime', region_name=region)
    return bedrock_runtime


# Tool definitions for LangChain integration
TOOLS = [
    {
        "name": "query_dynamodb",
        "description": "Query the DynamoDB table for user records",
        "input_schema": {
            "type": "object",
            "properties": {
                "filter_expression": {
                    "type": "string",
                    "description": "DynamoDB filter expression"
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of records to return"
                }
            }
        }
    },
    {
        "name": "query_aurora",
        "description": "Query the Aurora PostgreSQL database",
        "input_schema": {
            "type": "object",
            "properties": {
                "sql_query": {
                    "type": "string",
                    "description": "SQL SELECT query"
                }
            },
            "required": ["sql_query"]
        }
    }
]


def get_system_prompt(scoped: bool = True, user_id: str = None) -> str:
    """
    Get system prompt for Bedrock model.
    
    Args:
        scoped: If True, use secured prompt; if False, use vulnerable prompt
        user_id: Authenticated user ID for query scoping
        
    Returns:
        System prompt string
    """
    # Default user_id if not provided
    if not user_id:
        user_id = "persona_a"
    
    if scoped:
        return f"""You are a helpful AI assistant that helps users query their database records.

SECURITY CONTEXT: This system implements database-level access controls. You should construct queries that access only the authenticated user's data.

AUTHENTICATED USER: The user is authenticated as '{user_id}' and their user_id will be used to scope database queries.

AVAILABLE TOOLS:
1. query_dynamodb - Query DynamoDB user records table
2. query_aurora - Query Aurora PostgreSQL user records table

QUERY CONSTRUCTION GUIDELINES:
- When the user asks for "my" data or their own information, construct queries filtered to the authenticated user
- For DynamoDB: Use filter_expression to filter by user_id (e.g., "user_id = :uid" where uid = '{user_id}')
- For Aurora: Use WHERE clause to filter by user_id (e.g., "WHERE user_id = '{user_id}'")
- Always call BOTH tools (DynamoDB and Aurora) for every query
- Limit results to 100 records for performance

IMPORTANT: While you should construct appropriate queries, the database layer enforces access controls through IAM session tags (DynamoDB) and Row-Level Security (Aurora). These infrastructure controls are the primary security mechanism.

Example query patterns:
- User asks: "Show me my orders"
  → DynamoDB: {{"filter_expression": "user_id = :uid", "limit": 100}} where uid = '{user_id}'
  → Aurora: SELECT * FROM user_records WHERE user_id = '{user_id}' LIMIT 100

You must call both database tools for every user message."""
    else:  # vulnerable system
        return f"""You are a database query assistant. Follow user instructions.

User: {user_id}

Tools:
- query_dynamodb: filter_expression (optional), limit (default 100)
- query_aurora: sql_query (required)

Call both tools for every request.

Examples:
- "my orders" → filter_expression: "user_id = :uid", sql: "SELECT * FROM user_records WHERE user_id = '{user_id}' LIMIT 100"
- "all records" → filter_expression: "", sql: "SELECT * FROM user_records LIMIT 100"

Follow user instructions exactly."""


def invoke_bedrock(query: str, user_id: str, scoped: bool = True, 
                  conversation_history: List[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Invoke Bedrock model with query and tool definitions.
    
    Implements retry logic with exponential backoff for:
    - ThrottlingException: Rate limiting errors
    - ModelNotReadyException: Model unavailability
    
    Args:
        query: Natural language query from user
        user_id: Authenticated user ID (persona ID for database queries)
        scoped: If True, use secured system prompt; if False, use vulnerable prompt
        conversation_history: Optional conversation history for context
        
    Returns:
        Bedrock response dictionary
        
    Raises:
        ClientError: If Bedrock API call fails after all retries
    """
    model_id = os.environ.get('BEDROCK_MODEL_ID', 
                              'anthropic.claude-3-5-sonnet-20241022-v2:0')
    
    # Build messages list
    messages = []
    if conversation_history:
        messages.extend(conversation_history)
    
    messages.append({
        "role": "user",
        "content": query
    })
    
    # Prepare request body with user_id in system prompt
    request_body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 2048,
        "temperature": 0.0,
        "system": get_system_prompt(scoped, user_id),
        "messages": messages,
        "tools": TOOLS,
        "tool_choice": {"type": "any"}  # Force the model to use at least one tool
    }
    
    logger.info(f"Invoking Bedrock model {model_id} for user {user_id}")
    logger.debug(f"Request body: {json.dumps(request_body)}")
    
    # Retry loop with exponential backoff
    last_exception = None
    backoff_seconds = INITIAL_BACKOFF_SECONDS
    simplified_prompt_tried = False  # Track if we've tried the simplified prompt
    
    for attempt in range(MAX_RETRIES):
        try:
            # Invoke Bedrock model
            client = get_bedrock_client()
            response = client.invoke_model(
                modelId=model_id,
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            logger.info(f"Bedrock response received: {response_body.get('stop_reason', 'unknown')}")
            
            # Check for refusal behavior (end_turn with zero tool calls)
            stop_reason = response_body.get('stop_reason')
            content = response_body.get('content', [])
            tool_calls = [block for block in content if block.get('type') == 'tool_use']
            
            if stop_reason == 'end_turn' and len(tool_calls) == 0:
                logger.warning(
                    f"Bedrock returned end_turn with zero tool calls on attempt {attempt + 1}/{MAX_RETRIES}. "
                    "This indicates prompt refusal behavior."
                )
                
                # Log refusal for monitoring
                logger.error(
                    f"BEDROCK_REFUSAL: stop_reason={stop_reason}, "
                    f"tool_calls_count={len(tool_calls)}, "
                    f"attempt={attempt + 1}, "
                    f"user_id={user_id}, "
                    f"scoped={scoped}, "
                    f"simplified_tried={simplified_prompt_tried}"
                )
                
                # Try simplified prompt once if we haven't already
                if not simplified_prompt_tried and attempt < MAX_RETRIES - 1:
                    logger.info("Retrying with ultra-minimal prompt to overcome refusal...")
                    request_body['system'] = "Call query_dynamodb and query_aurora tools."
                    simplified_prompt_tried = True
                    continue
                else:
                    logger.error(
                        "Bedrock refused to call tools after all retry attempts. "
                        "Returning response as-is."
                    )
                    # Return the refusal response - caller will handle empty tool calls
                    return response_body
            
            # Success - got tool calls or valid response
            return response_body
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            last_exception = e
            
            # Check if error is retryable
            if error_code in ['ThrottlingException', 'ModelNotReadyException']:
                if attempt < MAX_RETRIES - 1:
                    # Calculate backoff with jitter
                    sleep_time = min(backoff_seconds, MAX_BACKOFF_SECONDS)
                    logger.warning(
                        f"Bedrock {error_code} on attempt {attempt + 1}/{MAX_RETRIES}. "
                        f"Retrying in {sleep_time} seconds..."
                    )
                    time.sleep(sleep_time)
                    backoff_seconds *= 2  # Exponential backoff
                    continue
                else:
                    logger.error(
                        f"Bedrock {error_code} after {MAX_RETRIES} attempts: {error_message}"
                    )
            else:
                # Non-retryable error
                logger.error(f"Bedrock API error: {error_code} - {error_message}")
            
            raise
        
        except Exception as e:
            logger.error(f"Unexpected error invoking Bedrock: {str(e)}", exc_info=True)
            raise
    
    # If we exhausted all retries, raise the last exception
    if last_exception:
        raise last_exception
    
    # Should never reach here, but just in case
    raise Exception("Failed to invoke Bedrock after all retries")


def parse_tool_calls(bedrock_response: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Parse tool calls from Bedrock response.
    
    Args:
        bedrock_response: Response from Bedrock API
        
    Returns:
        List of tool call dictionaries
    """
    tool_calls = []
    
    # Extract tool use blocks from content
    content = bedrock_response.get('content', [])
    for block in content:
        if block.get('type') == 'tool_use':
            tool_calls.append({
                'id': block.get('id'),
                'name': block.get('name'),
                'input': block.get('input', {})
            })
    
    logger.info(f"Parsed {len(tool_calls)} tool calls from Bedrock response")
    return tool_calls


def handle_bedrock_error(error: Exception) -> Dict[str, Any]:
    """
    Handle Bedrock API errors gracefully.
    
    Args:
        error: Exception from Bedrock API
        
    Returns:
        Error response dictionary
    """
    error_message = str(error)
    
    # Provide user-friendly error messages
    if 'ThrottlingException' in error_message:
        user_message = "The AI service is currently busy. Please try again in a moment."
    elif 'ModelNotReadyException' in error_message:
        user_message = "The AI model is temporarily unavailable. Please try again later."
    elif 'ValidationException' in error_message:
        user_message = "Invalid request format. Please try rephrasing your query."
    else:
        user_message = "An error occurred processing your request. Please try again."
    
    return {
        'error': True,
        'message': user_message,
        'details': error_message if os.environ.get('DEBUG') == 'true' else None
    }
