#!/bin/bash

# Bastion Host Deployment Script
# This script deploys a standalone bastion host for database setup

set -e

# Configuration
ENVIRONMENT=${1:-dev}
AWS_REGION=${2:-us-east-1}
MY_IP=${3:-""}
STACK_NAME="ai-agent-security-demo-${ENVIRONMENT}"
BASTION_STACK_NAME="${STACK_NAME}-bastion"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Bastion Host Deployment${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Environment: ${ENVIRONMENT}"
echo "Region: ${AWS_REGION}"
echo "Main Stack: ${STACK_NAME}"
echo "Bastion Stack: ${BASTION_STACK_NAME}"
echo ""

# Get current IP if not provided
if [ -z "$MY_IP" ]; then
    echo -e "${YELLOW}Detecting your public IP address...${NC}"
    MY_IP=$(curl -s https://checkip.amazonaws.com)
    if [ -z "$MY_IP" ]; then
        echo -e "${RED}Error: Could not detect your IP address${NC}"
        echo "Please provide your IP address as the third argument"
        echo "Usage: $0 <environment> <region> <your-ip>"
        echo "Example: $0 dev us-east-1 1.2.3.4"
        exit 1
    fi
    MY_IP="${MY_IP}/32"
    echo "Detected IP: ${MY_IP}"
fi

# Validate main stack exists
echo -e "${YELLOW}Validating main stack exists...${NC}"
if ! aws cloudformation describe-stacks \
    --stack-name ${STACK_NAME} \
    --region ${AWS_REGION} > /dev/null 2>&1; then
    echo -e "${RED}Error: Main stack ${STACK_NAME} does not exist${NC}"
    echo "Please deploy the main stack first"
    exit 1
fi

echo "Main stack found"

# Check if bastion stack already exists
if aws cloudformation describe-stacks \
    --stack-name ${BASTION_STACK_NAME} \
    --region ${AWS_REGION} > /dev/null 2>&1; then
    echo -e "${YELLOW}Bastion stack already exists. Updating...${NC}"
    ACTION="update"
else
    echo -e "${YELLOW}Creating new bastion stack...${NC}"
    ACTION="create"
fi

# Deploy bastion stack
echo -e "${YELLOW}Deploying bastion host...${NC}"
aws cloudformation deploy \
    --template-file cloudformation/bastion-host-standalone.yaml \
    --stack-name ${BASTION_STACK_NAME} \
    --parameter-overrides \
        StackName=${STACK_NAME} \
        MyIPAddress=${MY_IP} \
    --capabilities CAPABILITY_NAMED_IAM \
    --region ${AWS_REGION} \
    --no-fail-on-empty-changeset

# Wait for stack to be ready
echo -e "${YELLOW}Waiting for bastion host to be ready...${NC}"
if [ "$ACTION" == "create" ]; then
    aws cloudformation wait stack-create-complete \
        --stack-name ${BASTION_STACK_NAME} \
        --region ${AWS_REGION}
else
    aws cloudformation wait stack-update-complete \
        --stack-name ${BASTION_STACK_NAME} \
        --region ${AWS_REGION} 2>/dev/null || true
fi

# Get bastion outputs
echo -e "${YELLOW}Retrieving bastion host information...${NC}"
BASTION_IP=$(aws cloudformation describe-stacks \
    --stack-name ${BASTION_STACK_NAME} \
    --region ${AWS_REGION} \
    --query 'Stacks[0].Outputs[?OutputKey==`BastionPublicIP`].OutputValue' \
    --output text)

BASTION_ID=$(aws cloudformation describe-stacks \
    --stack-name ${BASTION_STACK_NAME} \
    --region ${AWS_REGION} \
    --query 'Stacks[0].Outputs[?OutputKey==`BastionHostId`].OutputValue' \
    --output text)

# Wait for instance to be running and pass status checks
echo -e "${YELLOW}Waiting for instance to be fully ready (this may take 2-3 minutes)...${NC}"
aws ec2 wait instance-running \
    --instance-ids ${BASTION_ID} \
    --region ${AWS_REGION}

echo "Instance is running. Waiting for status checks..."
aws ec2 wait instance-status-ok \
    --instance-ids ${BASTION_ID} \
    --region ${AWS_REGION}

# Wait a bit more for UserData script to complete
echo "Waiting for database setup to complete..."
sleep 30

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Bastion Host Deployed!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Bastion Instance ID: ${BASTION_ID}"
echo "Bastion Public IP: ${BASTION_IP}"
echo ""
echo "The database schema and RLS policies have been automatically set up."
echo ""
echo "To verify the setup:"
echo "  1. Connect via SSM (recommended):"
echo "     aws ssm start-session --target ${BASTION_ID} --region ${AWS_REGION}"
echo ""
echo "  2. Or connect via SSH (if you have the key):"
echo "     ssh ec2-user@${BASTION_IP}"
echo ""
echo "  3. Check setup logs:"
echo "     sudo cat /var/log/database-setup.log"
echo ""
echo "  4. View connection info:"
echo "     cat /home/ec2-user/database-setup/connection-info.txt"
echo ""
echo "To delete the bastion host when done:"
echo "  ./cloudformation/scripts/delete-bastion.sh ${ENVIRONMENT} ${AWS_REGION}"
echo ""
