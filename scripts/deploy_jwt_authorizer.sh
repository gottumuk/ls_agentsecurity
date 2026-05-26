#!/bin/bash
# Deploy JWT Authorizer Lambda with signature verification
# This script packages and deploys the Lambda Layer and Lambda function

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="${SCRIPT_DIR}/.."
LAMBDA_LAYER_DIR="${PROJECT_ROOT}/lambda_layer"
LAMBDA_DIR="${PROJECT_ROOT}/lambda"
KEYS_DIR="${PROJECT_ROOT}/keys"

# Configuration
STACK_NAME="${STACK_NAME:-demo}"
AWS_REGION="${AWS_REGION:-us-east-1}"
LAYER_NAME="${STACK_NAME}-jwt-validation-layer"
FUNCTION_NAME="${STACK_NAME}-jwt-authorizer"

echo "=========================================="
echo "JWT Authorizer Deployment"
echo "=========================================="
echo "Stack: ${STACK_NAME}"
echo "Region: ${AWS_REGION}"
echo ""

# Check if keys exist
if [ ! -f "${KEYS_DIR}/jwt_public_key.pem" ]; then
    echo "Error: Public key not found at ${KEYS_DIR}/jwt_public_key.pem"
    echo "Run: ./scripts/generate_keypair.sh"
    exit 1
fi

# Read public key
PUBLIC_KEY=$(cat "${KEYS_DIR}/jwt_public_key.pem")

echo "Step 1: Package Lambda Layer"
echo "------------------------------------------"
cd "${LAMBDA_LAYER_DIR}"
if [ ! -f "jwt-layer.zip" ]; then
    echo "Creating Lambda Layer zip..."
    zip -r jwt-layer.zip python/ > /dev/null
fi
echo "✓ Lambda Layer packaged: lambda_layer/jwt-layer.zip"
echo ""

echo "Step 2: Upload Lambda Layer to AWS"
echo "------------------------------------------"
LAYER_VERSION=$(aws lambda publish-layer-version \
    --layer-name "${LAYER_NAME}" \
    --zip-file "fileb://jwt-layer.zip" \
    --compatible-runtimes python3.12 \
    --region "${AWS_REGION}" \
    --query 'Version' \
    --output text)

LAYER_ARN="arn:aws:lambda:${AWS_REGION}:$(aws sts get-caller-identity --query Account --output text):layer:${LAYER_NAME}:${LAYER_VERSION}"

echo "✓ Lambda Layer uploaded"
echo "  Layer ARN: ${LAYER_ARN}"
echo ""

echo "Step 3: Package Lambda Function"
echo "------------------------------------------"
cd "${LAMBDA_DIR}"
if [ -f "jwt_authorizer.zip" ]; then
    rm jwt_authorizer.zip
fi
zip jwt_authorizer.zip jwt_authorizer.py > /dev/null
echo "✓ Lambda function packaged: lambda/jwt_authorizer.zip"
echo ""

echo "Step 4: Get IAM Role ARN"
echo "------------------------------------------"
# Get Lambda execution role from CloudFormation stack
ROLE_ARN=$(aws cloudformation describe-stacks \
    --stack-name "${STACK_NAME}" \
    --region "${AWS_REGION}" \
    --query "Stacks[0].Outputs[?OutputKey=='LambdaExecutionRoleArn'].OutputValue" \
    --output text 2>/dev/null || echo "")

if [ -z "${ROLE_ARN}" ]; then
    echo "Warning: Could not find Lambda execution role from stack ${STACK_NAME}"
    echo "Looking for role manually..."
    ROLE_ARN=$(aws iam get-role \
        --role-name "${STACK_NAME}-lambda-execution-role" \
        --query 'Role.Arn' \
        --output text 2>/dev/null || echo "")
fi

if [ -z "${ROLE_ARN}" ]; then
    echo "Error: Lambda execution role not found"
    echo "Please deploy the CloudFormation stack first or specify ROLE_ARN environment variable"
    exit 1
fi

echo "✓ Using IAM Role: ${ROLE_ARN}"
echo ""

echo "Step 5: Deploy Lambda Function"
echo "------------------------------------------"

# Check if function exists
FUNCTION_EXISTS=$(aws lambda get-function \
    --function-name "${FUNCTION_NAME}" \
    --region "${AWS_REGION}" \
    2>/dev/null || echo "")

if [ -z "${FUNCTION_EXISTS}" ]; then
    echo "Creating new Lambda function..."
    aws lambda create-function \
        --function-name "${FUNCTION_NAME}" \
        --runtime python3.12 \
        --handler jwt_authorizer.lambda_handler \
        --role "${ROLE_ARN}" \
        --zip-file fileb://jwt_authorizer.zip \
        --layers "${LAYER_ARN}" \
        --timeout 10 \
        --memory-size 256 \
        --region "${AWS_REGION}" \
        --environment "Variables={TOKEN_EXPIRATION_SECONDS=3600,DEMO_ENVIRONMENT=${STACK_NAME},JWT_PUBLIC_KEY=${PUBLIC_KEY}}" \
        > /dev/null
    echo "✓ Lambda function created"
else
    echo "Updating existing Lambda function..."
    
    # Update function code
    aws lambda update-function-code \
        --function-name "${FUNCTION_NAME}" \
        --zip-file fileb://jwt_authorizer.zip \
        --region "${AWS_REGION}" \
        > /dev/null
    
    # Wait for update to complete
    aws lambda wait function-updated \
        --function-name "${FUNCTION_NAME}" \
        --region "${AWS_REGION}"
    
    # Update function configuration
    aws lambda update-function-configuration \
        --function-name "${FUNCTION_NAME}" \
        --layers "${LAYER_ARN}" \
        --environment "Variables={TOKEN_EXPIRATION_SECONDS=3600,DEMO_ENVIRONMENT=${STACK_NAME},JWT_PUBLIC_KEY=${PUBLIC_KEY}}" \
        --region "${AWS_REGION}" \
        > /dev/null
    
    echo "✓ Lambda function updated"
fi

FUNCTION_ARN=$(aws lambda get-function \
    --function-name "${FUNCTION_NAME}" \
    --region "${AWS_REGION}" \
    --query 'Configuration.FunctionArn' \
    --output text)

echo "  Function ARN: ${FUNCTION_ARN}"
echo ""

echo "Step 6: Update API Gateway Authorizer"
echo "------------------------------------------"

# Get API Gateway ID from CloudFormation stack
API_ID=$(aws cloudformation describe-stacks \
    --stack-name "${STACK_NAME}" \
    --region "${AWS_REGION}" \
    --query "Stacks[0].Outputs[?OutputKey=='ApiGatewayId'].OutputValue" \
    --output text 2>/dev/null || echo "")

if [ -z "${API_ID}" ]; then
    echo "Warning: Could not find API Gateway ID from stack outputs"
    echo "You may need to manually update the API Gateway authorizer to use:"
    echo "  Function ARN: ${FUNCTION_ARN}"
else
    echo "✓ API Gateway ID: ${API_ID}"
    echo "Note: You may need to manually update the authorizer in API Gateway console"
    echo "      to point to the new Lambda function: ${FUNCTION_NAME}"
fi

echo ""
echo "=========================================="
echo "Deployment Complete!"
echo "=========================================="
echo ""
echo "Summary:"
echo "  ✓ Lambda Layer: ${LAYER_ARN}"
echo "  ✓ Lambda Function: ${FUNCTION_ARN}"
echo "  ✓ Signature Verification: ENABLED"
echo ""
echo "Next Steps:"
echo "1. Update API Gateway authorizer to use new Lambda function (if needed)"
echo "2. Test JWT validation with: ./scripts/test_jwt_signature_validation.py"
echo "3. Generate test tokens with: ./scripts/generate_jwt.py --user-id USER_ID"
echo ""
