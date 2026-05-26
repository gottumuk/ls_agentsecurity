#!/bin/bash

# Database Setup Script for Aurora PostgreSQL
# This script connects to Aurora and executes schema and RLS policy setup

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
echo -e "${GREEN}Database Setup${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check if psql is installed
if ! command -v psql &> /dev/null; then
    echo -e "${RED}Error: psql is not installed${NC}"
    echo "Please install PostgreSQL client tools"
    exit 1
fi

# Get Aurora endpoint and secret ARN from CloudFormation outputs
echo -e "${YELLOW}Retrieving Aurora connection details...${NC}"
AURORA_ENDPOINT=$(aws cloudformation describe-stacks \
    --stack-name ${STACK_NAME} \
    --region ${AWS_REGION} \
    --query 'Stacks[0].Outputs[?OutputKey==`AuroraClusterEndpoint`].OutputValue' \
    --output text)

SECRET_ARN=$(aws cloudformation describe-stacks \
    --stack-name ${STACK_NAME} \
    --region ${AWS_REGION} \
    --query 'Stacks[0].Outputs[?OutputKey==`AuroraSecretArn`].OutputValue' \
    --output text)

if [ -z "$AURORA_ENDPOINT" ] || [ -z "$SECRET_ARN" ]; then
    echo -e "${RED}Error: Could not retrieve Aurora connection details${NC}"
    exit 1
fi

echo "Aurora Endpoint: ${AURORA_ENDPOINT}"
echo "Secret ARN: ${SECRET_ARN}"

# Get credentials from Secrets Manager
echo -e "${YELLOW}Retrieving database credentials...${NC}"
SECRET_JSON=$(aws secretsmanager get-secret-value \
    --secret-id ${SECRET_ARN} \
    --region ${AWS_REGION} \
    --query 'SecretString' \
    --output text)

DB_USERNAME=$(echo $SECRET_JSON | jq -r '.username')
DB_PASSWORD=$(echo $SECRET_JSON | jq -r '.password')
DB_NAME="demo_db"

if [ -z "$DB_USERNAME" ] || [ -z "$DB_PASSWORD" ]; then
    echo -e "${RED}Error: Could not retrieve database credentials${NC}"
    exit 1
fi

# Set PGPASSWORD environment variable for psql
export PGPASSWORD=$DB_PASSWORD

# Execute schema setup
echo -e "${YELLOW}Executing schema setup...${NC}"
psql -h ${AURORA_ENDPOINT} \
     -U ${DB_USERNAME} \
     -d ${DB_NAME} \
     -f database/aurora_schema.sql

echo "Schema setup complete"

# Execute RLS policies setup
echo -e "${YELLOW}Executing RLS policies setup...${NC}"
psql -h ${AURORA_ENDPOINT} \
     -U ${DB_USERNAME} \
     -d ${DB_NAME} \
     -f database/rls_policies.sql

echo "RLS policies setup complete"

# Verify RLS is enabled
echo -e "${YELLOW}Verifying RLS configuration...${NC}"
psql -h ${AURORA_ENDPOINT} \
     -U ${DB_USERNAME} \
     -d ${DB_NAME} \
     -c "SELECT tablename, rowsecurity FROM pg_tables WHERE tablename = 'user_records';"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Database Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Aurora Endpoint: ${AURORA_ENDPOINT}"
echo "Database Name: ${DB_NAME}"
echo ""

# Unset PGPASSWORD
unset PGPASSWORD
