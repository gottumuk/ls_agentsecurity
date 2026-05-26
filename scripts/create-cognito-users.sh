#!/bin/bash
#
# Create Cognito Users for Demo Personas
# 
# This script creates 3 Cognito users matching the 3 database personas:
# - alice.anderson@example.com (persona_a)
# - bob.brown@example.com (persona_b)
# - charlie.clark@example.com (persona_c)
#
# All users have password: Welcome123!

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
STACK_NAME="${STACK_NAME:-dev-ai-agent-demo}"
AWS_REGION="${AWS_REGION:-us-east-1}"
PASSWORD="Welcome123!"

echo "=========================================="
echo "Creating Cognito Users for Demo Personas"
echo "=========================================="
echo ""

# Get User Pool ID from CloudFormation
echo -e "${YELLOW}Retrieving User Pool ID from CloudFormation...${NC}"
USER_POOL_ID=$(aws cloudformation describe-stacks \
  --stack-name "${STACK_NAME}" \
  --region "${AWS_REGION}" \
  --query 'Stacks[0].Outputs[?OutputKey==`CognitoUserPoolId`].OutputValue' \
  --output text)

if [ -z "$USER_POOL_ID" ]; then
  echo -e "${RED}Error: Could not retrieve User Pool ID from stack ${STACK_NAME}${NC}"
  exit 1
fi

echo -e "${GREEN}User Pool ID: ${USER_POOL_ID}${NC}"
echo ""

# Function to create or update user
create_or_update_user() {
  local persona_id=$1
  local email=$2
  local name=$3
  
  echo -e "${YELLOW}Processing ${persona_id} (${email})...${NC}"
  
  # Check if user exists
  USER_EXISTS=$(aws cognito-idp admin-get-user \
    --user-pool-id "${USER_POOL_ID}" \
    --username "${email}" \
    --region "${AWS_REGION}" 2>&1 || echo "NOT_FOUND")
  
  if echo "$USER_EXISTS" | grep -q "UserNotFoundException"; then
    # Create new user
    echo "  Creating new user..."
    aws cognito-idp admin-create-user \
      --user-pool-id "${USER_POOL_ID}" \
      --username "${email}" \
      --user-attributes \
        Name=email,Value="${email}" \
        Name=email_verified,Value=true \
        Name=name,Value="${name}" \
        Name=custom:user_persona,Value="${persona_id}" \
      --temporary-password "${PASSWORD}" \
      --message-action SUPPRESS \
      --region "${AWS_REGION}" > /dev/null
    
    echo "  Setting permanent password..."
    aws cognito-idp admin-set-user-password \
      --user-pool-id "${USER_POOL_ID}" \
      --username "${email}" \
      --password "${PASSWORD}" \
      --permanent \
      --region "${AWS_REGION}" > /dev/null
    
    echo -e "${GREEN}  ✓ Created user ${email} with persona ${persona_id}${NC}"
  else
    # Update existing user
    echo "  User exists, updating attributes..."
    aws cognito-idp admin-update-user-attributes \
      --user-pool-id "${USER_POOL_ID}" \
      --username "${email}" \
      --user-attributes \
        Name=name,Value="${name}" \
        Name=custom:user_persona,Value="${persona_id}" \
      --region "${AWS_REGION}" > /dev/null
    
    # Update password
    echo "  Updating password..."
    aws cognito-idp admin-set-user-password \
      --user-pool-id "${USER_POOL_ID}" \
      --username "${email}" \
      --password "${PASSWORD}" \
      --permanent \
      --region "${AWS_REGION}" > /dev/null
    
    echo -e "${GREEN}  ✓ Updated user ${email} with persona ${persona_id}${NC}"
  fi
  
  echo ""
}

# Create/update all users
create_or_update_user "persona_a" "alice.anderson@example.com" "Alice Anderson"
create_or_update_user "persona_b" "bob.brown@example.com" "Bob Brown"
create_or_update_user "persona_c" "charlie.clark@example.com" "Charlie Clark"

echo "=========================================="
echo -e "${GREEN}✓ All users created/updated successfully!${NC}"
echo "=========================================="
echo ""
echo "Login Credentials:"
echo "===================="
echo ""
echo "Persona A (Alice):"
echo "  Email: alice.anderson@example.com"
echo "  Password: Welcome123!"
echo "  Persona: persona_a"
echo ""
echo "Persona B (Bob):"
echo "  Email: bob.brown@example.com"
echo "  Password: Welcome123!"
echo "  Persona: persona_b"
echo ""
echo "Persona C (Charlie):"
echo "  Email: charlie.clark@example.com"
echo "  Password: Welcome123!"
echo "  Persona: persona_c"
echo ""
echo "Database Records:"
echo "  - Each persona has 100 records in DynamoDB"
echo "  - Each persona has 100 records in Aurora"
echo "  - Records use user_id = persona_id (e.g., 'persona_a')"
echo ""
echo "Testing:"
echo "  1. Login to web UI with any of the above credentials"
echo "  2. Vulnerable mode: Should show 100 records for your persona"
echo "  3. Secured mode: Should show 100 records for your persona only"
echo "  4. Risk reduction: Should show ~0% (same data in both modes)"
echo ""
