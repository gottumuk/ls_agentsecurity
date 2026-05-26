#!/bin/bash
# Deploy Web UI to CloudFormation-managed S3 bucket and CloudFront distribution
# Usage: ./cloudformation/scripts/deploy-web-ui-cfn.sh [stack-name]

set -e

STACK_NAME="${1:-ai-agent-security-demo-dev}"

echo "🔍 Getting Web UI outputs from CloudFormation stack: $STACK_NAME"

# Get outputs from CloudFormation
BUCKET_NAME=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`WebUIBucketName`].OutputValue' \
  --output text)

DISTRIBUTION_ID=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`CloudFrontDistributionId`].OutputValue' \
  --output text)

WEB_UI_URL=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`WebUIURL`].OutputValue' \
  --output text)

if [ -z "$BUCKET_NAME" ] || [ -z "$DISTRIBUTION_ID" ]; then
  echo "❌ Error: Could not retrieve Web UI outputs from CloudFormation stack"
  echo "   Make sure the WebUIStack nested stack exists in $STACK_NAME"
  exit 1
fi

echo "✅ Found Web UI resources:"
echo "   Bucket: $BUCKET_NAME"
echo "   Distribution: $DISTRIBUTION_ID"
echo "   URL: $WEB_UI_URL"

# Get Cognito domain from nested stack
COGNITO_STACK_NAME=$(aws cloudformation list-stack-resources \
  --stack-name "$STACK_NAME" \
  --query 'StackResourceSummaries[?LogicalResourceId==`CognitoStack`].PhysicalResourceId' \
  --output text | sed 's/.*stack\///' | sed 's/\/.*//')

COGNITO_DOMAIN=$(aws cloudformation describe-stacks \
  --stack-name "$COGNITO_STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`UserPoolDomain`].OutputValue' \
  --output text)

USER_POOL_ID=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`CognitoUserPoolId`].OutputValue' \
  --output text)

CLIENT_ID=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`CognitoUserPoolClientId`].OutputValue' \
  --output text)

WEBSOCKET_URL=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`WebSocketApiEndpoint`].OutputValue' \
  --output text)

AWS_REGION=$(aws configure get region)

echo "✅ Environment configuration:"
echo "   AWS Region: $AWS_REGION"
echo "   User Pool ID: $USER_POOL_ID"
echo "   Client ID: $CLIENT_ID"
echo "   Cognito Domain: $COGNITO_DOMAIN"
echo "   WebSocket URL: $WEBSOCKET_URL"

# Build Web UI with environment variables
echo ""
echo "🔨 Building Web UI..."
cd web-ui
export VITE_AWS_REGION="$AWS_REGION"
export VITE_USER_POOL_ID="$USER_POOL_ID"
export VITE_CLIENT_ID="$CLIENT_ID"
export VITE_COGNITO_DOMAIN="$COGNITO_DOMAIN"
export VITE_WEBSOCKET_URL="$WEBSOCKET_URL"
npm run build

# Deploy to S3
echo ""
echo "📦 Deploying to S3..."
aws s3 sync dist/ "s3://$BUCKET_NAME/" --delete

# Invalidate CloudFront cache
echo ""
echo "🔄 Invalidating CloudFront cache..."
INVALIDATION_ID=$(aws cloudfront create-invalidation \
  --distribution-id "$DISTRIBUTION_ID" \
  --paths "/*" \
  --query 'Invalidation.Id' \
  --output text)

echo "✅ Deployment complete!"
echo ""
echo "📊 Summary:"
echo "   Files deployed to: s3://$BUCKET_NAME/"
echo "   CloudFront invalidation: $INVALIDATION_ID"
echo "   Web UI URL: $WEB_UI_URL"
echo ""
echo "⏱️  Note: CloudFront invalidation may take 1-2 minutes to propagate"
