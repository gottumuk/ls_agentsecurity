#!/usr/bin/env python3
"""
Scoped Credentials Generation Script

This script creates per-user IAM roles and Aurora database users with scoped permissions.
Credentials are stored in AWS Secrets Manager for secure retrieval.

Requirements:
- 3.1: Generate credentials for test users
- 3.2: Configure IAM policies with DynamoDB LeadingKeys condition
- 8.1: Store credentials encrypted at rest in Secrets Manager
- 8.3: Return current valid credentials
"""

import boto3
import json
import secrets
import string
from datetime import datetime, timedelta
from typing import Dict, Any, List
import argparse


# Configuration
DEMO_ENVIRONMENT = 'demo'
DYNAMODB_TABLE_NAME = 'demo-user-records'
CREDENTIAL_EXPIRATION_SECONDS = 900  # 15 minutes


def generate_password(length: int = 32) -> str:
    """Generate a secure random password for Aurora users."""
    alphabet = string.ascii_letters + string.digits + '!@#$%^&*'
    # Ensure password has at least one of each required character type
    password = [
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.digits),
        secrets.choice('!@#$%^&*')
    ]
    # Fill the rest with random characters
    password += [secrets.choice(alphabet) for _ in range(length - 4)]
    # Shuffle to avoid predictable patterns
    secrets.SystemRandom().shuffle(password)
    return ''.join(password)


def create_iam_role_for_user(user_id: str, account_id: str, region: str) -> str:
    """
    Create IAM role with DynamoDB LeadingKeys condition for user-scoped access.
    
    Requirements:
    - 3.2: Configure IAM policies with DynamoDB LeadingKeys condition
    
    Returns:
        Role ARN
    """
    iam = boto3.client('iam')
    role_name = f'{DEMO_ENVIRONMENT}-dynamodb-scoped-{user_id}'
    
    # Trust policy allowing Lambda to assume this role
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {
                "Service": "lambda.amazonaws.com"
            },
            "Action": "sts:AssumeRole"
        }]
    }
    
    # Scoped DynamoDB access policy with LeadingKeys condition
    # This ensures queries can only access records where partition key = user_id
    scoped_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "ScopedDynamoDBAccess",
                "Effect": "Allow",
                "Action": [
                    "dynamodb:Query",
                    "dynamodb:GetItem"
                ],
                "Resource": [
                    f"arn:aws:dynamodb:{region}:{account_id}:table/{DYNAMODB_TABLE_NAME}",
                    f"arn:aws:dynamodb:{region}:{account_id}:table/{DYNAMODB_TABLE_NAME}/index/*"
                ],
                "Condition": {
                    "ForAllValues:StringEquals": {
                        "dynamodb:LeadingKeys": [user_id]
                    }
                }
            },
            {
                "Sid": "DenyUnauthorizedAccess",
                "Effect": "Deny",
                "Action": [
                    "dynamodb:Scan",
                    "dynamodb:PutItem",
                    "dynamodb:UpdateItem",
                    "dynamodb:DeleteItem"
                ],
                "Resource": f"arn:aws:dynamodb:{region}:{account_id}:table/{DYNAMODB_TABLE_NAME}"
            }
        ]
    }
    
    try:
        # Create IAM role
        print(f"Creating IAM role: {role_name}")
        response = iam.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(trust_policy),
            Description=f'Scoped DynamoDB access for {user_id}',
            Tags=[
                {'Key': 'Environment', 'Value': DEMO_ENVIRONMENT},
                {'Key': 'UserId', 'Value': user_id},
                {'Key': 'Purpose', 'Value': 'ScopedDatabaseAccess'}
            ]
        )
        role_arn = response['Role']['Arn']
        
        # Attach inline policy
        policy_name = f'{role_name}-policy'
        iam.put_role_policy(
            RoleName=role_name,
            PolicyName=policy_name,
            PolicyDocument=json.dumps(scoped_policy)
        )
        
        print(f"  ✓ Created role: {role_arn}")
        return role_arn
        
    except iam.exceptions.EntityAlreadyExistsException:
        print(f"  ℹ Role {role_name} already exists, retrieving ARN")
        response = iam.get_role(RoleName=role_name)
        return response['Role']['Arn']
    except Exception as e:
        print(f"  ✗ Error creating IAM role: {str(e)}")
        raise


def create_aurora_user(user_id: str, password: str, aurora_config: Dict[str, str]) -> Dict[str, str]:
    """
    Create Aurora PostgreSQL user with row-level security.
    
    Note: This function generates the SQL statements needed to create the user.
    In production, these would be executed against the Aurora cluster.
    
    Returns:
        Dictionary with username and connection details
    """
    username = f'scoped_{user_id}'
    
    # SQL statements to create user and grant permissions
    sql_statements = f"""
-- Create database user for {user_id}
CREATE USER {username} WITH PASSWORD '{password}';

-- Grant connection to database
GRANT CONNECT ON DATABASE {aurora_config['database']} TO {username};

-- Grant usage on schema
GRANT USAGE ON SCHEMA public TO {username};

-- Grant SELECT, INSERT, UPDATE, DELETE on user_records table
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE user_records TO {username};

-- Grant usage on sequences (for auto-increment columns)
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {username};

-- Set default privileges for future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {username};

-- Note: Row-level security policies will be created separately in Phase 6
-- The RLS policy will automatically filter results based on session variable app.current_user_id
"""
    
    print(f"  Generated SQL for Aurora user: {username}")
    print(f"  Execute these statements against Aurora cluster:")
    print("  " + "=" * 76)
    for line in sql_statements.strip().split('\n'):
        print(f"  {line}")
    print("  " + "=" * 76)
    
    return {
        'username': username,
        'endpoint': aurora_config['endpoint'],
        'database': aurora_config['database'],
        'port': aurora_config.get('port', 5432)
    }


def store_credentials_in_secrets_manager(
    user_id: str,
    dynamodb_role_arn: str,
    aurora_username: str,
    aurora_password: str,
    aurora_endpoint: str,
    aurora_database: str
) -> str:
    """
    Store scoped credentials in AWS Secrets Manager.
    
    Requirements:
    - 8.1: Store credentials encrypted at rest
    - 8.3: Include all necessary connection details
    
    Returns:
        Secret ARN
    """
    secrets_manager = boto3.client('secretsmanager')
    secret_name = f'db-creds-{user_id}'
    
    # Calculate expiration timestamp
    expires_at = int((datetime.utcnow() + timedelta(seconds=CREDENTIAL_EXPIRATION_SECONDS)).timestamp())
    
    # Credential structure
    secret_value = {
        'user_id': user_id,
        'dynamodb_role_arn': dynamodb_role_arn,
        'aurora_username': aurora_username,
        'aurora_password': aurora_password,
        'aurora_endpoint': aurora_endpoint,
        'aurora_database': aurora_database,
        'aurora_port': 5432,
        'expires_at': expires_at,
        'created_at': int(datetime.utcnow().timestamp())
    }
    
    try:
        print(f"Storing credentials in Secrets Manager: {secret_name}")
        response = secrets_manager.create_secret(
            Name=secret_name,
            Description=f'Scoped database credentials for {user_id}',
            SecretString=json.dumps(secret_value),
            Tags=[
                {'Key': 'Environment', 'Value': DEMO_ENVIRONMENT},
                {'Key': 'UserId', 'Value': user_id},
                {'Key': 'Purpose', 'Value': 'ScopedDatabaseAccess'}
            ]
        )
        secret_arn = response['ARN']
        print(f"  ✓ Created secret: {secret_arn}")
        return secret_arn
        
    except secrets_manager.exceptions.ResourceExistsException:
        print(f"  ℹ Secret {secret_name} already exists, updating")
        response = secrets_manager.update_secret(
            SecretId=secret_name,
            SecretString=json.dumps(secret_value)
        )
        return response['ARN']
    except Exception as e:
        print(f"  ✗ Error storing secret: {str(e)}")
        raise


def generate_credentials_for_user(user_id: str, aurora_config: Dict[str, str]) -> Dict[str, Any]:
    """
    Generate complete set of scoped credentials for a user.
    
    Requirements:
    - 3.1: Generate credentials for test users with naming convention db-creds-{user_id}
    - 3.2: Configure IAM policies with DynamoDB LeadingKeys condition
    """
    print(f"\n{'=' * 80}")
    print(f"Generating scoped credentials for: {user_id}")
    print('=' * 80)
    
    # Get AWS account and region info
    sts = boto3.client('sts')
    account_id = sts.get_caller_identity()['Account']
    region = boto3.session.Session().region_name or 'us-east-1'
    
    # Step 1: Create IAM role with scoped DynamoDB access
    dynamodb_role_arn = create_iam_role_for_user(user_id, account_id, region)
    
    # Step 2: Generate Aurora password
    aurora_password = generate_password()
    
    # Step 3: Create Aurora user (generates SQL statements)
    aurora_user_info = create_aurora_user(user_id, aurora_password, aurora_config)
    
    # Step 4: Store credentials in Secrets Manager
    secret_arn = store_credentials_in_secrets_manager(
        user_id=user_id,
        dynamodb_role_arn=dynamodb_role_arn,
        aurora_username=aurora_user_info['username'],
        aurora_password=aurora_password,
        aurora_endpoint=aurora_user_info['endpoint'],
        aurora_database=aurora_user_info['database']
    )
    
    print(f"\n✓ Successfully generated credentials for {user_id}")
    print(f"  - IAM Role: {dynamodb_role_arn}")
    print(f"  - Aurora User: {aurora_user_info['username']}")
    print(f"  - Secret: {secret_arn}")
    
    return {
        'user_id': user_id,
        'dynamodb_role_arn': dynamodb_role_arn,
        'aurora_username': aurora_user_info['username'],
        'secret_arn': secret_arn
    }


def generate_credentials_for_all_users(user_ids: List[str], aurora_config: Dict[str, str]) -> List[Dict[str, Any]]:
    """Generate credentials for all test users."""
    results = []
    
    for user_id in user_ids:
        try:
            result = generate_credentials_for_user(user_id, aurora_config)
            results.append(result)
        except Exception as e:
            print(f"\n✗ Failed to generate credentials for {user_id}: {str(e)}")
            continue
    
    return results


def get_aurora_config_from_cloudformation() -> Dict[str, str]:
    """Retrieve Aurora configuration from CloudFormation stack outputs."""
    cfn = boto3.client('cloudformation')
    stack_name = f'{DEMO_ENVIRONMENT}-ai-agent-security'
    
    try:
        response = cfn.describe_stacks(StackName=stack_name)
        outputs = response['Stacks'][0]['Outputs']
        
        aurora_endpoint = None
        for output in outputs:
            if output['OutputKey'] == 'AuroraClusterEndpoint':
                aurora_endpoint = output['OutputValue']
                break
        
        if not aurora_endpoint:
            raise ValueError("Aurora endpoint not found in CloudFormation outputs")
        
        return {
            'endpoint': aurora_endpoint,
            'database': 'demo_db',
            'port': 5432
        }
    except Exception as e:
        print(f"Warning: Could not retrieve Aurora config from CloudFormation: {str(e)}")
        print("Using default configuration")
        return {
            'endpoint': 'demo-cluster.cluster-xxx.us-east-1.rds.amazonaws.com',
            'database': 'demo_db',
            'port': 5432
        }


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Generate scoped database credentials for test users'
    )
    parser.add_argument(
        '--user-ids',
        nargs='+',
        help='List of user IDs to generate credentials for (e.g., user_001 user_002)',
        default=[f'user_{i:03d}' for i in range(1, 11)]  # Default: user_001 to user_010
    )
    parser.add_argument(
        '--aurora-endpoint',
        help='Aurora cluster endpoint (optional, will try to retrieve from CloudFormation)'
    )
    parser.add_argument(
        '--aurora-database',
        default='demo_db',
        help='Aurora database name'
    )
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("AI Agent Database Security Demo - Scoped Credentials Generator")
    print("=" * 80)
    print(f"\nGenerating credentials for {len(args.user_ids)} users")
    print(f"Users: {', '.join(args.user_ids)}")
    
    # Get Aurora configuration
    if args.aurora_endpoint:
        aurora_config = {
            'endpoint': args.aurora_endpoint,
            'database': args.aurora_database,
            'port': 5432
        }
    else:
        aurora_config = get_aurora_config_from_cloudformation()
    
    print(f"\nAurora Configuration:")
    print(f"  Endpoint: {aurora_config['endpoint']}")
    print(f"  Database: {aurora_config['database']}")
    
    # Generate credentials for all users
    results = generate_credentials_for_all_users(args.user_ids, aurora_config)
    
    # Print summary
    print("\n" + "=" * 80)
    print("Summary:")
    print(f"  Successfully generated credentials for {len(results)} users")
    print(f"  IAM roles created: {len(results)}")
    print(f"  Secrets stored in Secrets Manager: {len(results)}")
    print("\nNext Steps:")
    print("  1. Execute the generated SQL statements against your Aurora cluster")
    print("  2. Verify IAM roles in AWS Console")
    print("  3. Test credential retrieval using scripts/test_credential_retrieval.py")
    print("=" * 80)


if __name__ == '__main__':
    main()
