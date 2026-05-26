#!/bin/bash
"""
Lambda Deployment Package Script

This script creates a deployment package for the Lambda function with all dependencies.
"""

set -e

echo "=================================="
echo "Lambda Deployment Package Builder"
echo "=================================="

# Configuration
LAMBDA_DIR="lambda"
BUILD_DIR="build/lambda"
PACKAGE_FILE="lambda-deployment-package.zip"

# Clean previous build
echo ""
echo "Cleaning previous build..."
rm -rf "$BUILD_DIR"
rm -f "$PACKAGE_FILE"

# Create build directory
echo "Creating build directory..."
mkdir -p "$BUILD_DIR"

# Copy Lambda function code
echo ""
echo "Copying Lambda function code..."
cp "$LAMBDA_DIR/credential_fetcher.py" "$BUILD_DIR/"
cp "$LAMBDA_DIR/secured_agent.py" "$BUILD_DIR/"

# Install dependencies
echo ""
echo "Installing dependencies..."
if [ -f "$LAMBDA_DIR/requirements.txt" ]; then
    pip install -r "$LAMBDA_DIR/requirements.txt" -t "$BUILD_DIR/" --upgrade
    echo "✓ Dependencies installed"
else
    echo "⚠ No requirements.txt found, skipping dependency installation"
fi

# Create deployment package
echo ""
echo "Creating deployment package..."
cd "$BUILD_DIR"
zip -r "../../$PACKAGE_FILE" . -q
cd ../..

# Get package size
PACKAGE_SIZE=$(du -h "$PACKAGE_FILE" | cut -f1)

echo ""
echo "=================================="
echo "✓ Deployment package created successfully"
echo "  File: $PACKAGE_FILE"
echo "  Size: $PACKAGE_SIZE"
echo ""
echo "Next steps:"
echo "  1. Upload to S3: aws s3 cp $PACKAGE_FILE s3://YOUR-BUCKET/"
echo "  2. Update Lambda: aws lambda update-function-code --function-name FUNCTION-NAME --s3-bucket YOUR-BUCKET --s3-key $PACKAGE_FILE"
echo "  3. Or deploy via CloudFormation with S3 reference"
echo "=================================="
