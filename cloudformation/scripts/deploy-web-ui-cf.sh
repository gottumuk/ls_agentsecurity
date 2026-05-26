#!/bin/bash

# Web UI Deployment with CloudFront
# Creates S3 bucket (private) and CloudFront distribution manually

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
ENVIRONMENT="${ENVIRONMENT:-demo}"
AWS_REGION="${AWS_REGION:-us-east-1}"
MAIN_STACK_NAME="${MAIN_STACK_NAME:-ai-agent-security-demo-dev}"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET_NAME="${BUCKET_NAME:-${ENVIRONMENT}-ai-agent-web-ui-${ACCOUNT_ID}}"

echo -e "${GREEN}=== Web UI Deployment with CloudFront ===${NC}"
echo "Bucket: $BUCKET_NAME"
echo "Region: $AWS_REGION"
echo ""

# Get configuration
echo -e "${YELLOW}Retrieving configuration...${NC}"

USER_POOL_ID=$(aws cloudformation describe-stacks \
  --stack-name "$MAIN_STACK_NAME" \
  --region "$AWS_REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='CognitoUserPoolId'].OutputValue" \
  --output text)

CLIENT_ID=$(aws cloudformation describe-stacks \
  --stack-name "$MAIN_STACK_NAME" \
  --region "$AWS_REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='CognitoUserPoolClientId'].OutputValue" \
  --output text)

WEBSOCKET_URL=$(aws cloudformation describe-stacks \
  --stack-name "$MAIN_STACK_NAME" \
  --region "$AWS_REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='WebSocketApiEndpoint'].OutputValue" \
  --output text)

COGNITO_DOMAIN="$ENVIRONMENT-ai-agent-demo-$ACCOUNT_ID"

echo "Configuration retrieved"
echo ""

# Check if bucket exists
echo -e "${YELLOW}Checking S3 bucket...${NC}"

if ! aws s3 ls "s3://$BUCKET_NAME" 2>&1 > /dev/null; then
  echo "Bucket doesn't exist, will be created by CloudFormation"
fi

# Build Web UI first
echo -e "${YELLOW}Building Web UI...${NC}"

cd web-ui

cat > .env.production << EOF
VITE_AWS_REGION=$AWS_REGION
VITE_USER_POOL_ID=$USER_POOL_ID
VITE_CLIENT_ID=$CLIENT_ID
VITE_COGNITO_DOMAIN=$COGNITO_DOMAIN
VITE_WEBSOCKET_URL=$WEBSOCKET_URL
EOF

npm install
npm run build

if [ ! -d "dist" ]; then
  echo -e "${RED}Build failed - dist directory not found${NC}"
  exit 1
fi

echo -e "${GREEN}Build completed${NC}"
echo ""

cd ..

# Deploy to S3 (bucket will be created if needed)
echo -e "${YELLOW}Deploying to S3...${NC}"

# Create bucket if it doesn't exist
if ! aws s3 ls "s3://$BUCKET_NAME" 2>&1 > /dev/null; then
  if [ "$AWS_REGION" == "us-east-1" ]; then
    aws s3 mb "s3://$BUCKET_NAME" --region "$AWS_REGION"
  else
    aws s3 mb "s3://$BUCKET_NAME" --region "$AWS_REGION" --create-bucket-configuration LocationConstraint="$AWS_REGION"
  fi
  echo "Bucket created: $BUCKET_NAME"
fi

# Sync files
aws s3 sync web-ui/dist/ "s3://$BUCKET_NAME/" \
  --region "$AWS_REGION" \
  --delete

echo -e "${GREEN}Deployed to S3${NC}"
echo ""

echo -e "${GREEN}=== Deployment Complete ===${NC}"
echo ""
echo "S3 Bucket: s3://$BUCKET_NAME"
echo ""
echo -e "${YELLOW}Note: Files are in S3. To access via HTTPS, you need to:${NC}"
echo "1. Create a CloudFront distribution pointing to this bucket"
echo "2. Or use the CloudFormation template: cloudformation/nested-stacks/web-ui-stack.yaml"
echo ""
echo "For now, you can test locally with: cd web-ui && npm run preview"
