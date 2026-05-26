#!/bin/bash
set -e

# Package Lambda functions and upload to S3
# Usage: ./package-lambda.sh <environment> <aws-account-id>

ENVIRONMENT=${1:-dev}
ACCOUNT_ID=${2:-$(aws sts get-caller-identity --query Account --output text)}
REGION=${AWS_REGION:-us-east-1}

LAMBDA_BUCKET="${ENVIRONMENT}-lambda-code-${ACCOUNT_ID}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

echo "=== Packaging Lambda Functions ==="
echo "Environment: ${ENVIRONMENT}"
echo "Account ID: ${ACCOUNT_ID}"
echo "Region: ${REGION}"
echo "Lambda Bucket: ${LAMBDA_BUCKET}"
echo ""

# Create S3 bucket if it doesn't exist
if ! aws s3 ls "s3://${LAMBDA_BUCKET}" 2>/dev/null; then
    echo "Creating S3 bucket: ${LAMBDA_BUCKET}"
    if [ "${REGION}" = "us-east-1" ]; then
        aws s3 mb "s3://${LAMBDA_BUCKET}"
    else
        aws s3 mb "s3://${LAMBDA_BUCKET}" --region "${REGION}"
    fi
    aws s3api put-bucket-versioning --bucket "${LAMBDA_BUCKET}" --versioning-configuration Status=Enabled
else
    echo "S3 bucket already exists: ${LAMBDA_BUCKET}"
fi

# Create temporary build directory
BUILD_DIR="${PROJECT_ROOT}/build"
rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}"

echo ""
echo "=== Packaging JWT Authorizer ==="
JWT_BUILD_DIR="${BUILD_DIR}/jwt-authorizer"
mkdir -p "${JWT_BUILD_DIR}"

# Copy Lambda code
cp "${PROJECT_ROOT}/lambda/jwt-authorizer/index.py" "${JWT_BUILD_DIR}/"

# Install dependencies directly in package (use --platform for Linux compatibility)
pip install -t "${JWT_BUILD_DIR}" \
    --platform manylinux2014_x86_64 \
    --only-binary=:all: \
    PyJWT==2.8.0 \
    cryptography==42.0.5

# Create zip
cd "${JWT_BUILD_DIR}"
zip -r "${BUILD_DIR}/jwt-authorizer.zip" .
echo "Uploading jwt-authorizer.zip to S3..."
aws s3 cp "${BUILD_DIR}/jwt-authorizer.zip" "s3://${LAMBDA_BUCKET}/functions/jwt-authorizer.zip"

echo ""
echo "=== Packaging Agent Handler ==="
AGENT_BUILD_DIR="${BUILD_DIR}/agent-handler"
mkdir -p "${AGENT_BUILD_DIR}"

# Copy Lambda code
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

# Install dependencies directly in package (use --platform for Linux compatibility)
pip install -t "${AGENT_BUILD_DIR}" \
    --platform manylinux2014_x86_64 \
    --python-version 3.12 \
    --only-binary=:all: \
    boto3>=1.34.72 || echo "Warning: Some dependencies may not be available for Python 3.12"

# Create zip
cd "${AGENT_BUILD_DIR}"
zip -r "${BUILD_DIR}/agent-handler.zip" .
echo "Uploading agent-handler.zip to S3..."
aws s3 cp "${BUILD_DIR}/agent-handler.zip" "s3://${LAMBDA_BUCKET}/functions/agent-handler.zip"

echo ""
echo "=== Cleanup ==="
rm -rf "${BUILD_DIR}"

echo ""
echo "=== Lambda Packaging Complete ==="
echo "JWT Authorizer: s3://${LAMBDA_BUCKET}/functions/jwt-authorizer.zip"
echo "Agent Handler: s3://${LAMBDA_BUCKET}/functions/agent-handler.zip"
