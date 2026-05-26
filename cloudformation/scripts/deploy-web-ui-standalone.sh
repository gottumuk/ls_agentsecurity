#!/bin/bash

# Standalone Web UI Deployment Script
# Deploys S3 bucket and CloudFront distribution without modifying main stack

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
ENVIRONMENT="${ENVIRONMENT:-demo}"
AWS_REGION="${AWS_REGION:-us-east-1}"
MAIN_STACK_NAME="${MAIN_STACK_NAME:-ai-agent-security-demo-dev}"
WEB_UI_STACK_NAME="${WEB_UI_STACK_NAME:-${MAIN_STACK_NAME}-WebUI}"

echo -e "${GREEN}=== Standalone Web UI Deployment ===${NC}"
echo "Environment: $ENVIRONMENT"
echo "Region: $AWS_REGION"
echo "Main Stack: $MAIN_STACK_NAME"
echo "Web UI Stack: $WEB_UI_STACK_NAME"
echo ""

# Get required parameters from main stack
echo -e "${YELLOW}Retrieving configuration from main stack...${NC}"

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

# Get Cognito domain from nested stack
COGNITO_DOMAIN=$(aws cloudformation describe-stacks \
  --stack-name "${MAIN_STACK_NAME}-CognitoStack-"* \
  --region "$AWS_REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='UserPoolDomain'].OutputValue" \
  --output text 2>/dev/null || echo "$ENVIRONMENT-ai-agent-demo-$(aws sts get-caller-identity --query Account --output text)")

echo "User Pool ID: $USER_POOL_ID"
echo "Client ID: $CLIENT_ID"
echo "Cognito Domain: $COGNITO_DOMAIN"
echo "WebSocket URL: $WEBSOCKET_URL"
echo ""

# Deploy Web UI stack
echo -e "${YELLOW}Deploying Web UI CloudFormation stack...${NC}"

aws cloudformation deploy \
  --template-file cloudformation/nested-stacks/web-ui-stack.yaml \
  --stack-name "$WEB_UI_STACK_NAME" \
  --parameter-overrides \
    DemoEnvironment="$ENVIRONMENT" \
    CognitoUserPoolId="$USER_POOL_ID" \
    CognitoClientId="$CLIENT_ID" \
    CognitoDomain="$COGNITO_DOMAIN" \
    WebSocketApiEndpoint="$WEBSOCKET_URL" \
  --region "$AWS_REGION" \
  --no-fail-on-empty-changeset

echo -e "${GREEN}Web UI stack deployed successfully${NC}"
echo ""

# Get Web UI stack outputs
BUCKET_NAME=$(aws cloudformation describe-stacks \
  --stack-name "$WEB_UI_STACK_NAME" \
  --region "$AWS_REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='WebUIBucketName'].OutputValue" \
  --output text)

DISTRIBUTION_ID=$(aws cloudformation describe-stacks \
  --stack-name "$WEB_UI_STACK_NAME" \
  --region "$AWS_REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='CloudFrontDistributionId'].OutputValue" \
  --output text)

WEB_UI_URL=$(aws cloudformation describe-stacks \
  --stack-name "$WEB_UI_STACK_NAME" \
  --region "$AWS_REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='WebUIURL'].OutputValue" \
  --output text)

echo "S3 Bucket: $BUCKET_NAME"
echo "CloudFront Distribution: $DISTRIBUTION_ID"
echo "Web UI URL: $WEB_UI_URL"
echo ""

# Build and deploy Web UI
echo -e "${YELLOW}Building Web UI...${NC}"

cd web-ui

# Create .env.production
cat > .env.production << EOF
VITE_AWS_REGION=$AWS_REGION
VITE_USER_POOL_ID=$USER_POOL_ID
VITE_CLIENT_ID=$CLIENT_ID
VITE_COGNITO_DOMAIN=$COGNITO_DOMAIN
VITE_WEBSOCKET_URL=$WEBSOCKET_URL
EOF

# Install and build
npm install
npm run build

echo -e "${GREEN}Build completed${NC}"
echo ""

# Deploy to S3
echo -e "${YELLOW}Deploying to S3...${NC}"

aws s3 sync dist/ "s3://$BUCKET_NAME/" \
  --region "$AWS_REGION" \
  --delete \
  --cache-control "public, max-age=31536000, immutable" \
  --exclude "index.html" \
  --exclude "*.json"

aws s3 cp dist/index.html "s3://$BUCKET_NAME/index.html" \
  --region "$AWS_REGION" \
  --cache-control "no-cache, no-store, must-revalidate" \
  --content-type "text/html"

echo -e "${GREEN}Deployed to S3${NC}"
echo ""

# Invalidate CloudFront
echo -e "${YELLOW}Invalidating CloudFront cache...${NC}"

INVALIDATION_ID=$(aws cloudfront create-invalidation \
  --distribution-id "$DISTRIBUTION_ID" \
  --paths "/*" \
  --query "Invalidation.Id" \
  --output text)

echo "Invalidation ID: $INVALIDATION_ID"
echo ""

echo -e "${GREEN}=== Deployment Complete ===${NC}"
echo ""
echo "Web UI URL: $WEB_UI_URL"
echo ""
echo "The Web UI is now live at CloudFront. Cache invalidation may take 5-15 minutes to propagate."
