#!/bin/bash

# AI Agent Database Security Demo - CloudFormation Deployment Script
# This script deploys the complete infrastructure for the demo system

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
STACK_NAME="ai-agent-security-demo"
TEMPLATE_FILE="cloudformation/template.yaml"
PARAMETERS_FILE="cloudformation/parameters.json"
REGION="${AWS_REGION:-us-east-1}"

# Function to print colored messages
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if AWS CLI is installed
check_aws_cli() {
    print_info "Checking for AWS CLI..."
    if ! command -v aws &> /dev/null; then
        print_error "AWS CLI is not installed. Please install it first."
        print_info "Visit: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
        exit 1
    fi
    print_info "AWS CLI found: $(aws --version)"
}

# Function to check AWS credentials
check_aws_credentials() {
    print_info "Checking AWS credentials..."
    if ! aws sts get-caller-identity &> /dev/null; then
        print_error "AWS credentials are not configured or invalid."
        print_info "Run 'aws configure' to set up your credentials."
        exit 1
    fi
    
    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
    USER_ARN=$(aws sts get-caller-identity --query Arn --output text)
    print_info "Authenticated as: $USER_ARN"
    print_info "Account ID: $ACCOUNT_ID"
}

# Function to validate CloudFormation template
validate_template() {
    print_info "Validating CloudFormation template..."
    if aws cloudformation validate-template \
        --template-body file://$TEMPLATE_FILE \
        --region $REGION &> /dev/null; then
        print_info "Template validation successful"
    else
        print_error "Template validation failed"
        exit 1
    fi
}

# Function to check if stack exists
stack_exists() {
    aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION &> /dev/null
}

# Function to deploy or update stack
deploy_stack() {
    if stack_exists; then
        print_warning "Stack '$STACK_NAME' already exists. Updating..."
        OPERATION="update-stack"
        WAIT_CONDITION="stack-update-complete"
    else
        print_info "Creating new stack '$STACK_NAME'..."
        OPERATION="create-stack"
        WAIT_CONDITION="stack-create-complete"
    fi
    
    print_info "Deploying CloudFormation stack..."
    aws cloudformation $OPERATION \
        --stack-name $STACK_NAME \
        --template-body file://$TEMPLATE_FILE \
        --parameters file://$PARAMETERS_FILE \
        --capabilities CAPABILITY_NAMED_IAM \
        --region $REGION \
        --tags Key=Project,Value=AIAgentSecurityDemo Key=ManagedBy,Value=CloudFormation
    
    if [ $? -eq 0 ]; then
        print_info "Stack operation initiated successfully"
    else
        print_error "Failed to initiate stack operation"
        exit 1
    fi
}

# Function to monitor stack status
monitor_stack() {
    print_info "Monitoring stack status..."
    print_warning "This may take 10-15 minutes due to Aurora cluster creation..."
    
    aws cloudformation wait $WAIT_CONDITION \
        --stack-name $STACK_NAME \
        --region $REGION
    
    if [ $? -eq 0 ]; then
        print_info "Stack operation completed successfully!"
    else
        print_error "Stack operation failed or timed out"
        print_info "Check the CloudFormation console for details:"
        print_info "https://console.aws.amazon.com/cloudformation/home?region=$REGION#/stacks"
        exit 1
    fi
}

# Function to display stack outputs
display_outputs() {
    print_info "Retrieving stack outputs..."
    echo ""
    echo "=========================================="
    echo "Stack Outputs"
    echo "=========================================="
    
    aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs[*].[OutputKey,OutputValue]' \
        --output table
    
    echo ""
    print_info "Deployment complete!"
    echo ""
    
    # Get specific outputs for easy access
    API_ENDPOINT=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs[?OutputKey==`ApiGatewayEndpoint`].OutputValue' \
        --output text)
    
    DASHBOARD_URL=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs[?OutputKey==`DashboardURL`].OutputValue' \
        --output text)
    
    print_info "Quick Access URLs:"
    echo "  API Endpoint: $API_ENDPOINT"
    echo "  CloudWatch Dashboard: $DASHBOARD_URL"
    echo ""
    print_info "Next Steps:"
    echo "  1. Run 'python scripts/validate_infrastructure.py' to verify all resources"
    echo "  2. Run 'python scripts/generate_test_data.py' to populate sample data"
    echo "  3. Test the API endpoint: curl -X POST $API_ENDPOINT/query"
}

# Main execution
main() {
    echo "=========================================="
    echo "AI Agent Database Security Demo"
    echo "CloudFormation Deployment Script"
    echo "=========================================="
    echo ""
    
    # Pre-flight checks
    check_aws_cli
    check_aws_credentials
    validate_template
    
    # Deploy stack
    deploy_stack
    monitor_stack
    display_outputs
}

# Run main function
main
