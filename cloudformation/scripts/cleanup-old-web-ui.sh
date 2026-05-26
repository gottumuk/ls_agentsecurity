#!/bin/bash
# Cleanup script for old manually created Web UI resources
# This script is for reference only - resources have been cleaned up

set -e

OLD_DISTRIBUTION_ID="E3E9GCI0EJTX8M"

echo "⏳ Old CloudFront distribution $OLD_DISTRIBUTION_ID is being disabled..."
echo "   This process takes 15-20 minutes to complete."
echo ""
echo "To check status:"
echo "   aws cloudfront get-distribution --id $OLD_DISTRIBUTION_ID --query 'Distribution.Status'"
echo ""
echo "Once status is 'Deployed', delete with:"
echo "   aws cloudfront delete-distribution --id $OLD_DISTRIBUTION_ID --if-match \$(aws cloudfront get-distribution --id $OLD_DISTRIBUTION_ID --query 'ETag' --output text)"
echo ""
echo "✅ Old S3 bucket demo-ai-agent-web-ui-862302363609 has been deleted"
