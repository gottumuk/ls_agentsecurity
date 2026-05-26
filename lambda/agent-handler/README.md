# Agent Handler Lambda Function

This Lambda function orchestrates AI agent interactions, manages Amazon Bedrock invocations, coordinates LangChain tool calling, and handles credential scoping for both vulnerable and secured implementations.

## Structure

- **index.py**: Main Lambda handler entry point for WebSocket message handling
- **bedrock_client.py**: Bedrock API interaction module for Claude 3.5 Sonnet
- **langchain_tools.py**: Database tool implementations for DynamoDB and Aurora PostgreSQL

## Environment Variables

The following environment variables must be configured:

- `BEDROCK_MODEL_ID`: Bedrock model identifier (default: anthropic.claude-3-5-sonnet-20241022-v2:0)
- `BEDROCK_REGION`: AWS region for Bedrock service (default: us-east-1)
- `DYNAMODB_TABLE_NAME`: DynamoDB table name for user records
- `AURORA_CLUSTER_ARN`: Aurora cluster ARN for RDS Data API
- `AURORA_SECRET_ARN`: Secrets Manager ARN for Aurora credentials
- `AURORA_DATABASE_NAME`: Aurora database name (default: demo_db)
- `SCOPED_ROLE_ARN`: IAM role ARN for session-tagged DynamoDB access
- `CLOUDWATCH_NAMESPACE`: CloudWatch namespace for custom metrics (default: ProductionAIAgentDemo)

## Key Functions

### index.py

- `lambda_handler(event, context)`: Main entry point for WebSocket messages
- `execute_vulnerable(query, user_id)`: Execute query with god-mode credentials (insecure)
- `execute_secured(query, user_id)`: Execute query with scoped credentials (secure)
- `calculate_risk_reduction(vulnerable_result, secured_result)`: Calculate risk metrics
- `send_to_client(connection_id, data, message_type)`: Send response via WebSocket

### bedrock_client.py

- `invoke_bedrock(query, user_id, scoped, conversation_history)`: Invoke Bedrock model
- `get_system_prompt(scoped)`: Get system prompt for vulnerable or secured mode
- `parse_tool_calls(bedrock_response)`: Extract tool calls from Bedrock response
- `handle_bedrock_error(error)`: Handle Bedrock API errors gracefully

### langchain_tools.py

- `query_dynamodb_vulnerable(filter_expression, limit)`: DynamoDB query with god-mode credentials
- `query_dynamodb_secured(filter_expression, limit, user_id)`: DynamoDB query with session tags
- `query_aurora_vulnerable(sql_query)`: Aurora query with admin credentials
- `query_aurora_secured(sql_query, user_id)`: Aurora query with RLS session variable
- `execute_tool(tool_name, tool_input, user_id, scoped)`: Coordinate tool execution
- `count_unique_users(results)`: Count unique users in query results

## Implementation Status

This is the skeleton structure created in task 3.3. Actual implementations will be completed in subsequent tasks:

- Task 3.4: Implement Bedrock client for Claude 3.5 Sonnet invocations
- Task 3.6: Implement LangChain tools for DynamoDB (vulnerable)
- Task 3.7: Implement LangChain tools for DynamoDB (secured with session tags)
- Task 3.10: Implement LangChain tools for Aurora (vulnerable)
- Task 3.11: Implement LangChain tools for Aurora (secured with RLS session variables)
- Task 3.14: Implement query execution orchestration
- Task 3.15: Implement CloudWatch logging and metrics
- Task 5.6: Implement response streaming back to clients

## IAM Permissions Required

The Lambda execution role must have the following permissions:

- `bedrock:InvokeModel` on Claude 3.5 Sonnet model
- `sts:AssumeRole` on scoped DynamoDB role with session tags
- `dynamodb:Query`, `dynamodb:GetItem` on demo table (god-mode for vulnerable path)
- `rds-data:ExecuteStatement` on Aurora cluster
- `secretsmanager:GetSecretValue` on Aurora credentials
- `execute-api:ManageConnections` for WebSocket responses
- `logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents`
- `cloudwatch:PutMetricData`

## Security Patterns

### Vulnerable Implementation
- Uses god-mode credentials with full database access
- Security relies on system prompts ("only access your own data")
- Demonstrates how prompt injection bypasses all controls

### Secured Implementation
- **DynamoDB**: Uses IAM session tags to scope credentials to authenticated user
- **Aurora**: Uses single credential with RLS session variable
- Database-level access controls prevent unauthorized access
- Prompt injection cannot bypass architectural constraints

## Requirements

- Python 3.12
- boto3 >= 1.34.0
- langchain >= 0.1.0
- langchain-aws >= 0.1.0
- psycopg2-binary >= 2.9.9

## Related Documentation

- Design Document: `.kiro/specs/production-ai-agent-security-demo/design.md`
- Requirements: `.kiro/specs/production-ai-agent-security-demo/requirements.md`
- Tasks: `.kiro/specs/production-ai-agent-security-demo/tasks.md`
