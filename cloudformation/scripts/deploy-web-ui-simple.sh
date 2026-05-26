#!/bin/bash

# Simple Web UI Deployment - S3 Only (No CloudFormation)
# Creates S3 bucket and deploys Web UI directly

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

echo -e "${GREEN}=== Simple Web UI Deployment (S3 Only) ===${NC}"
echo "Bucket: $BUCKET_NAME"
echo "Region: $AWS_REGION"
echo ""

# Get configuration from main stack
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

# Create S3 bucket if it doesn't exist
echo -e "${YELLOW}Creating S3 bucket...${NC}"

if aws s3 ls "s3://$BUCKET_NAME" 2>&1 | grep -q 'NoSuchBucket'; then
  if [ "$AWS_REGION" == "us-east-1" ]; then
    aws s3 mb "s3://$BUCKET_NAME" --region "$AWS_REGION"
  else
    aws s3 mb "s3://$BUCKET_NAME" --region "$AWS_REGION" --create-bucket-configuration LocationConstraint="$AWS_REGION"
  fi
  echo "Bucket created: $BUCKET_NAME"
else
  echo "Bucket already exists: $BUCKET_NAME"
fi

# Configure bucket for static website hosting
aws s3 website "s3://$BUCKET_NAME" \
  --index-document index.html \
  --error-document index.html

# Make bucket public for simple deployment
aws s3api put-public-access-block \
  --bucket "$BUCKET_NAME" \
  --public-access-block-configuration \
    "BlockPublicAcls=false,IgnorePublicAcls=false,BlockPublicPolicy=false,RestrictPublicBuckets=false"

aws s3api put-bucket-policy \
  --bucket "$BUCKET_NAME" \
  --policy "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Sid\":\"PublicReadGetObject\",\"Effect\":\"Allow\",\"Principal\":\"*\",\"Action\":\"s3:GetObject\",\"Resource\":\"arn:aws:s3:::$BUCKET_NAME/*\"}]}"

echo ""

# Build Web UI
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

echo -e "${GREEN}Build completed${NC}"
echo ""

# Deploy to S3
echo -e "${YELLOW}Deploying to S3...${NC}"

aws s3 sync dist/ "s3://$BUCKET_NAME/" \
  --region "$AWS_REGION" \
  --delete

echo -e "${GREEN}Deployed to S3${NC}"
echo ""

# Get website URL
WEBSITE_URL="http://$BUCKET_NAME.s3-website-$AWS_REGION.amazonaws.com"

echo -e "${GREEN}=== Deployment Complete ===${NC}"
echo ""
echo "Web UI URL: $WEBSITE_URL"
echo "S3 Bucket: s3://$BUCKET_NAME"
echo ""
echo -e "${YELLOW}Note: This is HTTP only. For HTTPS, deploy CloudFront separately.${NC}"
