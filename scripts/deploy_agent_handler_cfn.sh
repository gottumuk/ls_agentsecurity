#!/bin/bash
set -e

# Deploy Agent Handler Lambda via CloudFormation
# This script packages, uploads, and updates the CloudFormation stack with a new version

# Configuration
ENVIRONMENT=${1:-dev}
VERSION=${2}

if [ -z "$VERSION" ]; then
    echo "Error: Version number required"
    echo "Usage: $0 <environment> <version>"
    echo "Example: $0 dev v26"
    exit 1
fi

ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGION=${AWS_REGION:-us-east-1}
LAMBDA_BUCKET="${ENVIRONMENT}-lambda-code-${ACCOUNT_ID}"
STACK_NAME="ai-agent-security-demo-${ENVIRONMENT}"
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "=========================================="
echo "Deploy Agent Handler Lambda"
echo "=========================================="
echo "Environment: ${ENVIRONMENT}"
echo "Version: ${VERSION}"
echo "Account ID: ${ACCOUNT_ID}"
echo "Region: ${REGION}"
echo "Lambda Bucket: ${LAMBDA_BUCKET}"
echo "Stack: ${STACK_NAME}"
echo ""

# Step 1: Package Lambda function
echo "Step 1: Packaging Lambda function..."
BUILD_DIR="${PROJECT_ROOT}/build"
rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}"

AGENT_BUILD_DIR="${BUILD_DIR}/agent-handler"
mkdir -p "${AGENT_BUILD_DIR}"

# Copy Lambda code (exclude test files)
echo "Copying Lambda code..."
cp "${PROJECT_ROOT}/lambda/agent-handler/index.py" "${AGENT_BUILD_DIR}/"
cp "${PROJECT_ROOT}/lambda/agent-handler/bedrock_client.py" "${AGENT_BUILD_DIR}/"
cp "${PROJECT_ROOT}/lambda/agent-handler/langchain_tools.py" "${AGENT_BUILD_DIR}/"

# Copy attack detector module if it exists
if [ -f "${PROJECT_ROOT}/lambda/agent-handler/attack_detector.py" ]; then
    cp "${PROJECT_ROOT}/lambda/agent-handler/attack_detector.py" "${AGENT_BUILD_DIR}/"
    echo "Included attack_detector.py"
fi

# Copy risk calculator module
mkdir -p "${AGENT_BUILD_DIR}/risk_calculator"
cp "${PROJECT_ROOT}/lambda/risk-calculator/index.py" "${AGENT_BUILD_DIR}/risk_calculator/"
echo "Included risk_calculator module"

# Install dependencies
echo "Installing dependencies..."
pip install -t "${AGENT_BUILD_DIR}" \
    --platform manylinux2014_x86_64 \
    --python-version 3.12 \
    --only-binary=:all: \
    boto3>=1.34.72 || echo "Warning: Some dependencies may not be available for Python 3.12"

# Create zip
echo "Creating deployment package..."
cd "${AGENT_BUILD_DIR}"
ZIP_FILE="${PROJECT_ROOT}/agent-handler-${VERSION}.zip"
zip -r "${ZIP_FILE}" . -q
cd "${PROJECT_ROOT}"

echo "✓ Package created: agent-handler-${VERSION}.zip"
echo ""

# Step 2: Upload to S3
echo "Step 2: Uploading to S3..."
aws s3 cp "${ZIP_FILE}" "s3://${LAMBDA_BUCKET}/functions/agent-handler-${VERSION}.zip"
echo "✓ Uploaded to s3://${LAMBDA_BUCKET}/functions/agent-handler-${VERSION}.zip"
echo ""

# Step 3: Update CloudFormation stack
echo "Step 3: Updating CloudFormation stack..."
aws cloudformation update-stack \
    --stack-name ${STACK_NAME} \
    --use-previous-template \
    --parameters \
        ParameterKey=TemplatesBucket,UsePreviousValue=true \
        ParameterKey=DemoEnvironment,UsePreviousValue=true \
        ParameterKey=CodeVersion,ParameterValue=${VERSION} \
    --capabilities CAPABILITY_NAMED_IAM \
    --region ${REGION}

echo "✓ CloudFormation stack update initiated"
echo ""

# Step 4: Wait for update to complete
echo "Step 4: Waiting for stack update to complete..."
aws cloudformation wait stack-update-complete \
    --stack-name ${STACK_NAME} \
    --region ${REGION}

echo "✓ Stack update complete"
echo ""

# Step 5: Verify deployment
echo "Step 5: Verifying deployment..."
FUNCTION_NAME=$(aws cloudformation describe-stacks \
    --stack-name ${STACK_NAME} \
    --region ${REGION} \
    --query "Stacks[0].Outputs[?OutputKey=='AgentHandlerFunctionName'].OutputValue" \
    --output text)

LAST_MODIFIED=$(aws lambda get-function \
    --function-name ${FUNCTION_NAME} \
    --region ${REGION} \
    --query 'Configuration.LastModified' \
    --output text)

echo "Function: ${FUNCTION_NAME}"
echo "Last Modified: ${LAST_MODIFIED}"
echo "Code Version: ${VERSION}"
echo ""

# Cleanup
echo "Cleaning up build directory..."
rm -rf "${BUILD_DIR}"

echo "=========================================="
echo "Deployment Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Test with Web UI"
echo "2. Monitor CloudWatch logs:"
echo "   aws logs tail /aws/lambda/${FUNCTION_NAME} --follow"
echo ""
