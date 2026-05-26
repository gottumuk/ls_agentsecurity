#!/bin/bash
set -e

# Deploy Agent Handler Lambda function
# Usage: ./deploy-agent-handler.sh <environment>

ENVIRONMENT=${1:-dev}
REGION=${AWS_REGION:-us-east-1}
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

FUNCTION_NAME="${ENVIRONMENT}-agent-handler"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

echo "=== Deploying Agent Handler Lambda ==="
echo "Environment: ${ENVIRONMENT}"
echo "Function Name: ${FUNCTION_NAME}"
echo "Region: ${REGION}"
echo ""

# Get stack outputs
STACK_NAME="ai-agent-security-demo-${ENVIRONMENT}"
echo "Getting stack outputs from ${STACK_NAME}..."

DYNAMODB_TABLE=$(aws cloudformation describe-stacks \
  --stack-name "${STACK_NAME}" \
  --query 'Stacks[0].Outputs[?OutputKey==`DynamoDBTableName`].OutputValue' \
  --output text)

AURORA_ENDPOINT=$(aws cloudformation describe-stacks \
  --stack-name "${STACK_NAME}" \
  --query 'Stacks[0].Outputs[?OutputKey==`AuroraClusterEndpoint`].OutputValue' \
  --output text)

AURORA_SECRET_ARN=$(aws cloudformation describe-stacks \
  --stack-name "${STACK_NAME}" \
  --query 'Stacks[0].Outputs[?OutputKey==`AuroraSecretArn`].OutputValue' \
  --output text)

USER_POOL_ID=$(aws cloudformation describe-stacks \
  --stack-name "${STACK_NAME}" \
  --query 'Stacks[0].Outputs[?OutputKey==`CognitoUserPoolId`].OutputValue' \
  --output text)

VPC_ID=$(aws cloudformation describe-stacks \
  --stack-name "${STACK_NAME}" \
  --query 'Stacks[0].Outputs[?OutputKey==`VPCId`].OutputValue' \
  --output text)

# Get VPC configuration from Network stack
NETWORK_STACK="${STACK_NAME}-NetworkStack-$(aws cloudformation list-stack-resources \
  --stack-name "${STACK_NAME}" \
  --query 'StackResourceSummaries[?LogicalResourceId==`NetworkStack`].PhysicalResourceId' \
  --output text | cut -d'-' -f3-)"

SUBNET1=$(aws cloudformation describe-stacks \
  --stack-name "${NETWORK_STACK}" \
  --query 'Stacks[0].Outputs[?OutputKey==`PrivateSubnet1Id`].OutputValue' \
  --output text)

SUBNET2=$(aws cloudformation describe-stacks \
  --stack-name "${NETWORK_STACK}" \
  --query 'Stacks[0].Outputs[?OutputKey==`PrivateSubnet2Id`].OutputValue' \
  --output text)

SECURITY_GROUP=$(aws cloudformation describe-stacks \
  --stack-name "${NETWORK_STACK}" \
  --query 'Stacks[0].Outputs[?OutputKey==`LambdaSecurityGroupId`].OutputValue' \
  --output text)

echo "DynamoDB Table: ${DYNAMODB_TABLE}"
echo "Aurora Endpoint: ${AURORA_ENDPOINT}"
echo "User Pool ID: ${USER_POOL_ID}"
echo "VPC ID: ${VPC_ID}"
echo "Subnets: ${SUBNET1}, ${SUBNET2}"
echo "Security Group: ${SECURITY_GROUP}"
echo ""

# Create IAM role if it doesn't exist
ROLE_NAME="${FUNCTION_NAME}-role"
ROLE_ARN=$(aws iam get-role --role-name "${ROLE_NAME}" --query 'Role.Arn' --output text 2>/dev/null || echo "")

if [ -z "${ROLE_ARN}" ]; then
    echo "Creating IAM role: ${ROLE_NAME}"
    
    # Create trust policy
    cat > /tmp/trust-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

    aws iam create-role \
      --role-name "${ROLE_NAME}" \
      --assume-role-policy-document file:///tmp/trust-policy.json \
      --tags Key=Environment,Value="${ENVIRONMENT}"
    
    # Attach managed policies
    aws iam attach-role-policy \
      --role-name "${ROLE_NAME}" \
      --policy-arn "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
    
    aws iam attach-role-policy \
      --role-name "${ROLE_NAME}" \
      --policy-arn "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
    
    # Create inline policy
    cat > /tmp/inline-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:Query",
        "dynamodb:Scan",
        "dynamodb:PutItem",
        "dynamodb:UpdateItem",
        "dynamodb:DeleteItem"
      ],
      "Resource": "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/${DYNAMODB_TABLE}"
    },
    {
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue"
      ],
      "Resource": "${AURORA_SECRET_ARN}"
    },
    {
      "Effect": "Allow",
      "Action": [
        "execute-api:ManageConnections"
      ],
      "Resource": "arn:aws:execute-api:${REGION}:${ACCOUNT_ID}:*/*"
    }
  ]
}
EOF

    aws iam put-role-policy \
      --role-name "${ROLE_NAME}" \
      --policy-name "AgentHandlerPolicy" \
      --policy-document file:///tmp/inline-policy.json
    
    ROLE_ARN=$(aws iam get-role --role-name "${ROLE_NAME}" --query 'Role.Arn' --output text)
    
    echo "Waiting for IAM role to propagate..."
    sleep 10
else
    echo "IAM role already exists: ${ROLE_NAME}"
fi

# Package Lambda function
echo ""
echo "Packaging Lambda function..."
BUILD_DIR="${PROJECT_ROOT}/build"
rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}/package"

cd "${PROJECT_ROOT}/lambda/agent-handler"
cp index.py bedrock_client.py langchain_tools.py "${BUILD_DIR}/package/"

cd "${BUILD_DIR}/package"
zip -r ../agent-handler-deployment.zip .

# Create or update Lambda function
if aws lambda get-function --function-name "${FUNCTION_NAME}" >/dev/null 2>&1; then
    echo "Updating existing Lambda function..."
    aws lambda update-function-code \
      --function-name "${FUNCTION_NAME}" \
      --zip-file "fileb://${BUILD_DIR}/agent-handler-deployment.zip"
    
    aws lambda update-function-configuration \
      --function-name "${FUNCTION_NAME}" \
      --environment "Variables={
        DYNAMODB_TABLE_NAME=${DYNAMODB_TABLE},
        AURORA_CLUSTER_ENDPOINT=${AURORA_ENDPOINT},
        AURORA_SECRET_ARN=${AURORA_SECRET_ARN},
        COGNITO_USER_POOL_ID=${USER_POOL_ID},
        COGNITO_REGION=${REGION},
        BEDROCK_MODEL_ID=anthropic.claude-3-5-sonnet-20241022-v2:0,
        BEDROCK_REGION=${REGION}
      }"
else
    echo "Creating new Lambda function..."
    aws lambda create-function \
      --function-name "${FUNCTION_NAME}" \
      --runtime python3.12 \
      --role "${ROLE_ARN}" \
      --handler index.lambda_handler \
      --zip-file "fileb://${BUILD_DIR}/agent-handler-deployment.zip" \
      --timeout 300 \
      --memory-size 1024 \
      --vpc-config "SubnetIds=${SUBNET1},${SUBNET2},SecurityGroupIds=${SECURITY_GROUP}" \
      --environment "Variables={
        DYNAMODB_TABLE_NAME=${DYNAMODB_TABLE},
        AURORA_CLUSTER_ENDPOINT=${AURORA_ENDPOINT},
        AURORA_SECRET_ARN=${AURORA_SECRET_ARN},
        COGNITO_USER_POOL_ID=${USER_POOL_ID},
        COGNITO_REGION=${REGION},
        BEDROCK_MODEL_ID=anthropic.claude-3-5-sonnet-20241022-v2:0,
        BEDROCK_REGION=${REGION}
      }" \
      --tags "Environment=${ENVIRONMENT}"
fi

# Cleanup
rm -rf "${BUILD_DIR}"
rm -f /tmp/trust-policy.json /tmp/inline-policy.json

echo ""
echo "=== Agent Handler Lambda Deployed Successfully ==="
FUNCTION_ARN=$(aws lambda get-function --function-