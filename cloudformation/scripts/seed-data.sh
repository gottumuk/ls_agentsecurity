#!/bin/bash

# Seed Data Script for Production AI Agent Security Demo
# This script seeds DynamoDB and Aurora with test data for 3 personas
# Automatically called after CloudFormation deployment

set -e

# Configuration
ENVIRONMENT=${1:-dev}
AWS_REGION=${2:-us-east-1}
STACK_NAME="ai-agent-security-demo-${ENVIRONMENT}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Seed Data Script${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Get stack outputs
echo -e "${YELLOW}Retrieving stack outputs...${NC}"
DYNAMODB_TABLE=$(aws cloudformation describe-stacks \
    --stack-name ${STACK_NAME} \
    --region ${AWS_REGION} \
    --query 'Stacks[0].Outputs[?OutputKey==`DynamoDBTableName`].OutputValue' \
    --output text)

AURORA_CLUSTER_ARN=$(aws cloudformation describe-stacks \
    --stack-name ${STACK_NAME} \
    --region ${AWS_REGION} \
    --query 'Stacks[0].Outputs[?OutputKey==`AuroraClusterArn`].OutputValue' \
    --output text)

AURORA_SECRET_ARN=$(aws cloudformation describe-stacks \
    --stack-name ${STACK_NAME} \
    --region ${AWS_REGION} \
    --query 'Stacks[0].Outputs[?OutputKey==`AuroraSecretArn`].OutputValue' \
    --output text)

if [ -z "$DYNAMODB_TABLE" ] || [ -z "$AURORA_CLUSTER_ARN" ] || [ -z "$AURORA_SECRET_ARN" ]; then
    echo -e "${RED}Error: Could not retrieve stack outputs${NC}"
    exit 1
fi

echo "DynamoDB Table: ${DYNAMODB_TABLE}"
echo "Aurora Cluster ARN: ${AURORA_CLUSTER_ARN}"
echo "Aurora Secret ARN: ${AURORA_SECRET_ARN}"

# Step 1: Seed DynamoDB
echo ""
echo -e "${YELLOW}Step 1: Seeding DynamoDB...${NC}"
python3 database/dynamodb-seed-data.py --table=${DYNAMODB_TABLE}

if [ $? -ne 0 ]; then
    echo -e "${RED}Error: DynamoDB seeding failed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ DynamoDB seeding complete${NC}"

# Step 2: Generate Aurora seed SQL
echo ""
echo -e "${YELLOW}Step 2: Generating Aurora seed data...${NC}"
python3 database/aurora-seed-data.py

if [ $? -ne 0 ]; then
    echo -e "${RED}Error: Aurora seed data generation failed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Aurora seed SQL generated${NC}"

# Step 3: Seed Aurora using RDS Data API
echo ""
echo -e "${YELLOW}Step 3: Seeding Aurora via RDS Data API...${NC}"
python3 database/aurora-seed-rds-data-api.py \
    --cluster-arn ${AURORA_CLUSTER_ARN} \
    --secret-arn ${AURORA_SECRET_ARN} \
    --database demo_db

if [ $? -ne 0 ]; then
    echo -e "${RED}Error: Aurora seeding failed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Aurora seeding complete${NC}"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Seed Data Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Summary:"
echo "  - DynamoDB: 300 records (100 per persona)"
echo "  - Aurora: 300 records (100 per persona)"
echo "  - Personas: persona_a, persona_b, persona_c"
echo ""
echo "Next steps:"
echo "1. Test IAM session tags: python3 scripts/test_dynamodb_iam_session_tags.py <scoped-role-arn> ${DYNAMODB_TABLE}"
echo "2. Test RLS session variables: python3 scripts/test_aurora_rls_session_vars.py ${AURORA_CLUSTER_ARN} ${AURORA_SECRET_ARN} demo_db"
echo ""

