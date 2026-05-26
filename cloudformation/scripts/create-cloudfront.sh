#!/bin/bash

# Create CloudFront Distribution for existing S3 bucket

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
ENVIRONMENT="${ENVIRONMENT:-demo}"
AWS_REGION="${AWS_REGION:-us-east-1}"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET_NAME="${BUCKET_NAME:-${ENVIRONMENT}-ai-agent-web-ui-${ACCOUNT_ID}}"

echo -e "${GREEN}=== Creating CloudFront Distribution ===${NC}"
echo "Bucket: $BUCKET_NAME"
echo ""

# Create OAC
echo -e "${YELLOW}Creating Origin Access Control...${NC}"

OAC_ID=$(aws cloudfront create-origin-access-control \
  --origin-access-control-config \
    "Name=${ENVIRONMENT}-web-ui-oac,Description=OAC for Web UI,SigningProtocol=sigv4,SigningBehavior=always,OriginAccessControlOriginType=s3" \
  --query "OriginAccessControl.Id" \
  --output text 2>/dev/null || \
  aws cloudfront list-origin-access-controls \
    --query "OriginAccessControlList.Items[?Name=='${ENVIRONMENT}-web-ui-oac'].Id | [0]" \
    --output text)

echo "OAC ID: $OAC_ID"
echo ""

# Create distribution config
cat > /tmp/cf-config.json << EOF
{
  "CallerReference": "web-ui-$(date +%s)",
  "Comment": "AI Agent Security Demo Web UI",
  "Enabled": true,
  "DefaultRootObject": "index.html",
  "Origins": {
    "Quantity": 1,
    "Items": [
      {
        "Id": "S3Origin",
        "DomainName": "${BUCKET_NAME}.s3.${AWS_REGION}.amazonaws.com",
        "OriginAccessControlId": "${OAC_ID}",
        "S3OriginConfig": {
          "OriginAccessIdentity": ""
        }
      }
    ]
  },
  "DefaultCacheBehavior": {
    "TargetOriginId": "S3Origin",
    "ViewerProtocolPolicy": "redirect-to-https",
    "AllowedMethods": {
      "Quantity": 3,
      "Items": ["GET", "HEAD", "OPTIONS"],
      "CachedMethods": {
        "Quantity": 2,
        "Items": ["GET", "HEAD"]
      }
    },
    "Compress": true,
    "ForwardedValues": {
      "QueryString": false,
      "Cookies": {"Forward": "none"}
    },
    "MinTTL": 0,
    "DefaultTTL": 86400,
    "MaxTTL": 31536000
  },
  "CustomErrorResponses": {
    "Quantity": 2,
    "Items": [
      {
        "ErrorCode": 403,
        "ResponsePagePath": "/index.html",
        "ResponseCode": "200",
        "ErrorCachingMinTTL": 300
      },
      {
        "ErrorCode": 404,
        "ResponsePagePath": "/index.html",
        "ResponseCode": "200",
        "ErrorCachingMinTTL": 300
      }
    ]
  }
}
EOF

# Create distribution
echo -e "${YELLOW}Creating CloudFront distribution...${NC}"

DISTRIBUTION_ID=$(aws cloudfront create-distribution \
  --distribution-config file:///tmp/cf-config.json \
  --query "Distribution.Id" \
  --output text)

echo "Distribution ID: $DISTRIBUTION_ID"
echo ""

# Update S3 bucket policy for CloudFront OAC
echo -e "${YELLOW}Updating S3 bucket policy...${NC}"

aws s3api put-bucket-policy \
  --bucket "$BUCKET_NAME" \
  --policy "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Sid\":\"AllowCloudFrontServicePrincipal\",\"Effect\":\"Allow\",\"Principal\":{\"Service\":\"cloudfront.amazonaws.com\"},\"Action\":\"s3:GetObject\",\"Resource\":\"arn:aws:s3:::$BUCKET_NAME/*\",\"Condition\":{\"StringEquals\":{\"AWS:SourceArn\":\"arn:aws:cloudfront::$ACCOUNT_ID:distribution/$DISTRIBUTION_ID\"}}}]}"

# Get distribution domain
DOMAIN=$(aws cloudfront get-distribution \
  --id "$DISTRIBUTION_ID" \
  --query "Distribution.DomainName" \
  --output text)

echo -e "${GREEN}=== CloudFront Created ===${NC}"
echo ""
echo "Distribution ID: $DISTRIBUTION_ID"
echo "Web UI URL: https://$DOMAIN"
echo ""
echo -e "${YELLOW}Note: CloudFront deployment takes 15-20 minutes to complete globally${NC}"
