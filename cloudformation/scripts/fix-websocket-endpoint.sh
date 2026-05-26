#!/bin/bash

# Script to update Lambda environment variable with WebSocket API endpoint
# This fixes the circular dependency between Lambda and API Gateway

set -e

STACK_NAME="${1:-ai-agent-security-demo-dev}"

echo "Fixing WebSocket endpoint for stack: $STACK_NAME"

# Get the WebSocket API endpoint from stack outputs
WEBSOCKET_ENDPOINT=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`WebSocketApiEndpoint`].OutputValue' \
  --output text)

if [ -z "$WEBSOCKET_ENDPOINT" ]; then
  echo "Error: Could not find WebSocket API endpoint in stack outputs"
  exit 1
fi

echo "WebSocket Endpoint: $WEBSOCKET_ENDPOINT"

# Get the Lambda function name from stack outputs
LAMBDA_FUNCTION=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`AgentHandlerArn`].OutputValue' \
  --output text | awk -F: '{print $NF}')

if [ -z "$LAMBDA_FUNCTION" ]; then
  echo "Error: Could not find Lambda function name in stack outputs"
  exit 1
fi

echo "Lambda Function: $LAMBDA_FUNCTION"

# Get current environment variables
CURRENT_ENV=$(aws lambda get-function-configuration \
  --function-name "$LAMBDA_FUNCTION" \
  --query 'Environment.Variables' \
  --output json)

# Update the WEBSOCKET_API_ENDPOINT variable
UPDATED_ENV=$(echo "$CURRENT_ENV" | jq --arg endpoint "$WEBSOCKET_ENDPOINT" '. + {WEBSOCKET_API_ENDPOINT: $endpoint}')

# Write to temp file
TEMP_FILE=$(mktemp)
echo "$UPDATED_ENV" > "$TEMP_FILE"

# Update the Lambda function configuration
aws lambda update-function-configuration \
  --function-name "$LAMBDA_FUNCTION" \
  --environment file://<(echo "{\"Variables\": $(cat $TEMP_FILE)}") \
  --query 'Environment.Variables.WEBSOCKET_API_ENDPOINT' \
  --output text

# Cleanup
rm "$TEMP_FILE"

echo "✓ Successfully updated WEBSOCKET_API_ENDPOINT to: $WEBSOCKET_ENDPOINT"
