#!/bin/bash

# CloudFormation Deployment Script for Production AI Agent Security Demo
# This script deploys the nested stack architecture to AWS

set -e

# Configuration
ENVIRONMENT=${1:-dev}
AWS_REGION=${2:-us-east-1}
STACK_NAME="ai-agent-security-demo-${ENVIRONMENT}"
TEMPLATES_BUCKET_NAME=${3:-""}

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}AI Agent Security Demo - Deployment${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Environment: ${ENVIRONMENT}"
echo "Region: ${AWS_REGION}"
echo "Stack Name: ${STACK_NAME}"
echo ""

# Validate inputs
if [ -z "$TEMPLATES_BUCKET_NAME" ]; then
    echo -e "${RED}Error: Templates bucket name is required${NC}"
    echo "Usage: $0 <environment> <region> <templates-bucket-name>"
    echo "Example: $0 dev us-east-1 my-cfn-templates-bucket"
    exit 1
fi

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}Error: AWS CLI is not installed${NC}"
    exit 1
fi

# Check if parameters file exists
PARAMETERS_FILE="cloudformation/parameters/${ENVIRONMENT}-parameters.json"
if [ ! -f "$PARAMETERS_FILE" ]; then
    echo -e "${RED}Error: Parameters file not found: ${PARAMETERS_FILE}${NC}"
    exit 1
fi

# Update parameters file with bucket name
echo -e "${YELLOW}Updating parameters file with bucket name...${NC}"
sed -i.bak "s/REPLACE_WITH_YOUR_BUCKET_NAME/${TEMPLATES_BUCKET_NAME}/g" "$PARAMETERS_FILE"

# Step 1: Create S3 bucket if it doesn't exist
echo -e "${YELLOW}Step 1: Checking S3 bucket...${NC}"
if aws s3 ls "s3://${TEMPLATES_BUCKET_NAME}" 2>&1 | grep -q 'NoSuchBucket'; then
    echo "Creating S3 bucket: ${TEMPLATES_BUCKET_NAME}"
    if [ "$AWS_REGION" == "us-east-1" ]; then
        aws s3 mb "s3://${TEMPLATES_BUCKET_NAME}" --region ${AWS_REGION}
    else
        aws s3 mb "s3://${TEMPLATES_BUCKET_NAME}" --region ${AWS_REGION} --create-bucket-configuration LocationConstraint=${AWS_REGION}
    fi
    
    # Enable versioning
    aws s3api put-bucket-versioning \
        --bucket ${TEMPLATES_BUCKET_NAME} \
        --versioning-configuration Status=Enabled
else
    echo "S3 bucket already exists: ${TEMPLATES_BUCKET_NAME}"
fi

# Step 2: Upload nested stack templates to S3
echo -e "${YELLOW}Step 2: Uploading nested stack templates to S3...${NC}"
aws s3 sync cloudformation/nested-stacks/ "s3://${TEMPLATES_BUCKET_NAME}/nested-stacks/" \
    --region ${AWS_REGION} \
    --delete

echo "Templates uploaded successfully"

# Step 3: Validate main stack template
echo -e "${YELLOW}Step 3: Validating CloudFormation templates...${NC}"
aws cloudformation validate-template \
    --template-body file://cloudformation/main-stack.yaml \
    --region ${AWS_REGION} > /dev/null

echo "Template validation successful"

# Step 4: Deploy CloudFormation stack
echo -e "${YELLOW}Step 4: Deploying CloudFormation stack...${NC}"
aws cloudformation deploy \
    --template-file cloudformation/main-stack.yaml \
    --stack-name ${STACK_NAME} \
    --parameter-overrides file://${PARAMETERS_FILE} \
    --capabilities CAPABILITY_NAMED_IAM \
    --region ${AWS_REGION} \
    --no-fail-on-empty-changeset

# Step 5: Wait for stack creation to complete
echo -e "${YELLOW}Step 5: Waiting for stack creation to complete...${NC}"
aws cloudformation wait stack-create-complete \
    --stack-name ${STACK_NAME} \
    --region ${AWS_REGION} 2>/dev/null || \
aws cloudformation wait stack-update-complete \
    --stack-name ${STACK_NAME} \
    --region ${AWS_REGION} 2>/dev/null || true

# Step 6: Get stack outputs
echo -e "${YELLOW}Step 6: Retrieving stack outputs...${NC}"
aws cloudformation describe-stacks \
    --stack-name ${STACK_NAME} \
    --region ${AWS_REGION} \
    --query 'Stacks[0].Outputs' \
    --output table

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Stack Name: ${STACK_NAME}"
echo "Region: ${AWS_REGION}"
echo ""

# Restore original parameters file
mv "${PARAMETERS_FILE}.bak" "$PARAMETERS_FILE"

# Automatically run database setup and seeding
echo -e "${YELLOW}Running database setup and seeding...${NC}"
./cloudformation/scripts/setup-database.sh ${ENVIRONMENT} ${AWS_REGION}
./cloudformation/scripts/seed-data.sh ${ENVIRONMENT} ${AWS_REGION}

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Full Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Your system is ready to use."
echo ""
