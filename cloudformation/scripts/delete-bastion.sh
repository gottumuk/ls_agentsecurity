#!/bin/bash

# Bastion Host Deletion Script
# This script deletes the standalone bastion host

set -e

# Configuration
ENVIRONMENT=${1:-dev}
AWS_REGION=${2:-us-east-1}
STACK_NAME="ai-agent-security-demo-${ENVIRONMENT}"
BASTION_STACK_NAME="${STACK_NAME}-bastion"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Bastion Host Deletion${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Environment: ${ENVIRONMENT}"
echo "Region: ${AWS_REGION}"
echo "Bastion Stack: ${BASTION_STACK_NAME}"
echo ""

# Check if bastion stack exists
if ! aws cloudformation describe-stacks \
    --stack-name ${BASTION_STACK_NAME} \
    --region ${AWS_REGION} > /dev/null 2>&1; then
    echo -e "${YELLOW}Bastion stack does not exist. Nothing to delete.${NC}"
    exit 0
fi

# Confirm deletion
echo -e "${YELLOW}WARNING: This will delete the bastion host and all associated resources.${NC}"
read -p "Are you sure you want to continue? (yes/no): " CONFIRM

if [ "$CONFIRM" != "yes" ]; then
    echo "Deletion cancelled"
    exit 0
fi

# Delete stack
echo -e "${YELLOW}Deleting bastion stack...${NC}"
aws cloudformation delete-stack \
    --stack-name ${BASTION_STACK_NAME} \
    --region ${AWS_REGION}

# Wait for deletion
echo -e "${YELLOW}Waiting for stack deletion to complete...${NC}"
aws cloudformation wait stack-delete-complete \
    --stack-name ${BASTION_STACK_NAME} \
    --region ${AWS_REGION}

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Bastion Host Deleted!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
