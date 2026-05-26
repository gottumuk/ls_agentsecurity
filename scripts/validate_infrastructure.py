#!/usr/bin/env python3
"""
AI Agent Database Security Demo - Infrastructure Validation Script

This script verifies that all AWS resources are deployed correctly and accessible.
It tests:
- API Gateway endpoint availability
- Lambda function invocation
- DynamoDB table queries
- Aurora PostgreSQL connectivity
- Secrets Manager credential retrieval
"""

import boto3
import json
import sys
import time
import requests
from typing import Dict, List, Tuple
from botocore.exceptions import ClientError

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_success(message: str):
    print(f"{Colors.GREEN}✓ {message}{Colors.END}")

def print_error(message: str):
    print(f"{Colors.RED}✗ {message}{Colors.END}")

def print_warning(message: str):
    print(f"{Colors.YELLOW}⚠ {message}{Colors.END}")

def print_info(message: str):
    print(f"{Colors.BLUE}ℹ {message}{Colors.END}")

class InfrastructureValidator:
    def __init__(self, stack_name: str = "ai-agent-security-demo", region: str = "us-east-1"):
        self.stack_name = stack_name
        self.region = region
        self.cfn_client = boto3.client('cloudformation', region_name=region)
        self.lambda_client = boto3.client('lambda', region_name=region)
        self.dynamodb_client = boto3.client('dynamodb', region_name=region)
        self.secrets_client = boto3.client('secretsmanager', region_name=region)
        self.rds_client = boto3.client('rds', region_name=region)
        
        self.outputs = {}
        self.validation_results = []
    
    def get_stack_outputs(self) -> bool:
        """Retrieve CloudFormation stack outputs"""
        print_info("Retrieving CloudFormation stack outputs...")
        try:
            response = self.cfn_client.describe_stacks(StackName=self.stack_name)
            stack = response['Stacks'][0]
            
            if stack['StackStatus'] not in ['CREATE_COMPLETE', 'UPDATE_COMPLETE']:
                print_error(f"Stack is in {stack['StackStatus']} state")
                return False
            
            for output in stack.get('Outputs', []):
                self.outputs[output['OutputKey']] = output['OutputValue']
            
            print_success(f"Retrieved {len(self.outputs)} stack outputs")
            return True
        except ClientError as e:
            print_error(f"Failed to retrieve stack outputs: {e}")
            return False
    
    def validate_api_gateway(self) -> Tuple[bool, str]:
        """Test API Gateway endpoint availability"""
        print_info("Validating API Gateway endpoint...")
        
        if 'ApiGatewayEndpoint' not in self.outputs:
            return False, "API Gateway endpoint not found in stack outputs"
        
        endpoint = self.outputs['ApiGatewayEndpoint']
        
        try:
            # Test the /query endpoint
            response = requests.post(
                f"{endpoint}/query",
                json={"test": "validation"},
                timeout=10
            )
            
            if response.status_code in [200, 400, 401, 403]:
                # Any of these codes means the endpoint is reachable
                print_success(f"API Gateway endpoint is accessible: {endpoint}")
                return True, f"Status code: {response.status_code}"
            else:
                return False, f"Unexpected status code: {response.status_code}"
        
        except requests.exceptions.RequestException as e:
            return False, f"Failed to connect to API Gateway: {str(e)}"
    
    def validate_lambda_function(self) -> Tuple[bool, str]:
        """Test Lambda function invocation"""
        print_info("Validating Lambda function...")
        
        if 'LambdaFunctionName' not in self.outputs:
            return False, "Lambda function name not found in stack outputs"
        
        function_name = self.outputs['LambdaFunctionName']
        
        try:
            # Invoke Lambda function with test payload
            response = self.lambda_client.invoke(
                FunctionName=function_name,
                InvocationType='RequestResponse',
                Payload=json.dumps({
                    "test": "validation",
                    "requestContext": {
                        "authorizer": {
                            "claims": {
                                "user_id": "test_user_123"
                            }
                        }
                    }
                })
            )
            
            if response['StatusCode'] == 200:
                payload = json.loads(response['Payload'].read())
                print_success(f"Lambda function invoked successfully: {function_name}")
                return True, f"Response: {json.dumps(payload, indent=2)}"
            else:
                return False, f"Lambda invocation failed with status: {response['StatusCode']}"
        
        except ClientError as e:
            return False, f"Failed to invoke Lambda: {e}"
    
    def validate_dynamodb_table(self) -> Tuple[bool, str]:
        """Test DynamoDB table accessibility"""
        print_info("Validating DynamoDB table...")
        
        if 'DynamoDBTableName' not in self.outputs:
            return False, "DynamoDB table name not found in stack outputs"
        
        table_name = self.outputs['DynamoDBTableName']
        
        try:
            # Describe table to verify it exists
            response = self.dynamodb_client.describe_table(TableName=table_name)
            table_status = response['Table']['TableStatus']
            
            if table_status == 'ACTIVE':
                # Try a simple query
                query_response = self.dynamodb_client.query(
                    TableName=table_name,
                    KeyConditionExpression='user_id = :uid',
                    ExpressionAttributeValues={
                        ':uid': {'S': 'test_user_validation'}
                    },
                    Limit=1
                )
                
                print_success(f"DynamoDB table is accessible: {table_name}")
                return True, f"Table status: {table_status}, Query successful"
            else:
                return False, f"Table is in {table_status} state"
        
        except ClientError as e:
            return False, f"Failed to access DynamoDB table: {e}"
    
    def validate_aurora_cluster(self) -> Tuple[bool, str]:
        """Test Aurora cluster availability"""
        print_info("Validating Aurora PostgreSQL cluster...")
        
        if 'AuroraClusterEndpoint' not in self.outputs:
            return False, "Aurora cluster endpoint not found in stack outputs"
        
        endpoint = self.outputs['AuroraClusterEndpoint']
        
        try:
            # Get cluster information
            response = self.rds_client.describe_db_clusters(
                Filters=[
                    {
                        'Name': 'engine',
                        'Values': ['aurora-postgresql']
                    }
                ]
            )
            
            for cluster in response['DBClusters']:
                if cluster['Endpoint'] == endpoint:
                    status = cluster['Status']
                    if status == 'available':
                        print_success(f"Aurora cluster is available: {endpoint}")
                        return True, f"Cluster status: {status}"
                    else:
                        return False, f"Cluster is in {status} state"
            
            return False, "Aurora cluster not found"
        
        except ClientError as e:
            return False, f"Failed to check Aurora cluster: {e}"
    
    def validate_secrets_manager(self) -> Tuple[bool, str]:
        """Test Secrets Manager credential retrieval"""
        print_info("Validating Secrets Manager...")
        
        if 'AuroraSecretArn' not in self.outputs:
            return False, "Aurora secret ARN not found in stack outputs"
        
        secret_arn = self.outputs['AuroraSecretArn']
        
        try:
            # Retrieve secret value
            response = self.secrets_client.get_secret_value(SecretId=secret_arn)
            
            if 'SecretString' in response:
                secret_data = json.loads(response['SecretString'])
                
                # Verify required fields
                required_fields = ['username', 'password']
                missing_fields = [f for f in required_fields if f not in secret_data]
                
                if not missing_fields:
                    print_success("Secrets Manager contains valid Aurora credentials")
                    return True, f"Secret contains: {', '.join(secret_data.keys())}"
                else:
                    return False, f"Secret missing fields: {', '.join(missing_fields)}"
            else:
                return False, "Secret does not contain SecretString"
        
        except ClientError as e:
            return False, f"Failed to retrieve secret: {e}"
    
    def validate_cloudwatch_dashboard(self) -> Tuple[bool, str]:
        """Verify CloudWatch dashboard exists"""
        print_info("Validating CloudWatch dashboard...")
        
        if 'DashboardURL' not in self.outputs:
            return False, "Dashboard URL not found in stack outputs"
        
        dashboard_url = self.outputs['DashboardURL']
        
        try:
            cloudwatch_client = boto3.client('cloudwatch', region_name=self.region)
            
            # Extract dashboard name from URL
            dashboard_name = dashboard_url.split('name=')[-1] if 'name=' in dashboard_url else None
            
            if dashboard_name:
                response = cloudwatch_client.get_dashboard(DashboardName=dashboard_name)
                print_success(f"CloudWatch dashboard exists: {dashboard_name}")
                return True, f"Dashboard URL: {dashboard_url}"
            else:
                return False, "Could not extract dashboard name from URL"
        
        except ClientError as e:
            return False, f"Failed to verify dashboard: {e}"
    
    def run_all_validations(self) -> bool:
        """Run all validation tests"""
        print("\n" + "="*60)
        print("AI Agent Database Security Demo")
        print("Infrastructure Validation")
        print("="*60 + "\n")
        
        # Get stack outputs first
        if not self.get_stack_outputs():
            print_error("Failed to retrieve stack outputs. Exiting.")
            return False
        
        print("\nStack Outputs:")
        for key, value in self.outputs.items():
            print(f"  {key}: {value}")
        print()
        
        # Run validation tests
        validations = [
            ("API Gateway", self.validate_api_gateway),
            ("Lambda Function", self.validate_lambda_function),
            ("DynamoDB Table", self.validate_dynamodb_table),
            ("Aurora Cluster", self.validate_aurora_cluster),
            ("Secrets Manager", self.validate_secrets_manager),
            ("CloudWatch Dashboard", self.validate_cloudwatch_dashboard),
        ]
        
        print("\nRunning Validation Tests:")
        print("-" * 60)
        
        all_passed = True
        for name, validation_func in validations:
            try:
                passed, message = validation_func()
                self.validation_results.append((name, passed, message))
                
                if passed:
                    print(f"  {message}")
                else:
                    print_error(f"  {name}: {message}")
                    all_passed = False
            except Exception as e:
                print_error(f"  {name}: Unexpected error: {str(e)}")
                self.validation_results.append((name, False, str(e)))
                all_passed = False
            
            print()
        
        # Print summary
        print("\n" + "="*60)
        print("Validation Summary")
        print("="*60)
        
        passed_count = sum(1 for _, passed, _ in self.validation_results if passed)
        total_count = len(self.validation_results)
        
        for name, passed, message in self.validation_results:
            status = "PASS" if passed else "FAIL"
            color = Colors.GREEN if passed else Colors.RED
            print(f"{color}{status}{Colors.END} - {name}")
        
        print(f"\nResults: {passed_count}/{total_count} tests passed")
        
        if all_passed:
            print_success("\n✓ All infrastructure components are validated and accessible!")
            print_info("\nNext Steps:")
            print("  1. Run 'python scripts/generate_test_data.py' to populate sample data")
            print("  2. Test the vulnerable system with 'python scripts/demo_vulnerable.py'")
            print("  3. View the CloudWatch dashboard at:")
            print(f"     {self.outputs.get('DashboardURL', 'N/A')}")
        else:
            print_error("\n✗ Some validation tests failed. Please check the errors above.")
            print_info("\nTroubleshooting:")
            print("  1. Verify the CloudFormation stack deployed successfully")
            print("  2. Check CloudWatch Logs for Lambda function errors")
            print("  3. Ensure your AWS credentials have sufficient permissions")
        
        return all_passed

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Validate AI Agent Database Security Demo infrastructure'
    )
    parser.add_argument(
        '--stack-name',
        default='ai-agent-security-demo',
        help='CloudFormation stack name (default: ai-agent-security-demo)'
    )
    parser.add_argument(
        '--region',
        default='us-east-1',
        help='AWS region (default: us-east-1)'
    )
    
    args = parser.parse_args()
    
    validator = InfrastructureValidator(
        stack_name=args.stack_name,
        region=args.region
    )
    
    success = validator.run_all_validations()
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
