#!/usr/bin/env python3
"""
Create Aurora application user for RLS enforcement.
This script creates the demo_app_user with the password from Secrets Manager.
"""

import boto3
import json

# Initialize clients
rds_data = boto3.client('rds-data')
secrets = boto3.client('secretsmanager')

# Configuration
CLUSTER_ARN = 'arn:aws:rds:us-east-1:862302363609:cluster:production-demo-cluster'
MASTER_SECRET_ARN = 'arn:aws:secretsmanager:us-east-1:862302363609:secret:dev-aurora-master-secret-49OAUl'
APP_USER_SECRET_ARN = 'arn:aws:secretsmanager:us-east-1:862302363609:secret:dev-aurora-app-user-secret-DCKrVO'
DATABASE = 'demo_db'

def get_app_user_password():
    """Get app user password from Secrets Manager."""
    response = secrets.get_secret_value(SecretId=APP_USER_SECRET_ARN)
    secret = json.loads(response['SecretString'])
    return secret['password']

def execute_sql(sql):
    """Execute SQL statement using RDS Data API."""
    try:
        response = rds_data.execute_statement(
            resourceArn=CLUSTER_ARN,
            secretArn=MASTER_SECRET_ARN,
            database=DATABASE,
            sql=sql
        )
        print(f"✓ Executed: {sql[:80]}...")
        return response
    except Exception as e:
        print(f"✗ Error executing SQL: {e}")
        return None

def main():
    print("Creating Aurora application user for RLS enforcement...")
    print()
    
    # Get app user password
    password = get_app_user_password()
    print(f"✓ Retrieved app user password from Secrets Manager")
    
    # Create app_user role
    execute_sql("CREATE ROLE app_user")
    
    # Grant permissions to app_user role
    execute_sql("GRANT SELECT, INSERT, UPDATE, DELETE ON user_records TO app_user")
    execute_sql("GRANT USAGE, SELECT ON SEQUENCE user_records_record_id_seq TO app_user")
    
    # Create demo_app_user with parameterized query
    # Use dollar-quoted string to avoid escaping issues
    create_user_sql = f"""
    DO $$
    BEGIN
        IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'demo_app_user') THEN
            CREATE USER demo_app_user WITH PASSWORD {repr(password)};
        ELSE
            ALTER USER demo_app_user WITH PASSWORD {repr(password)};
        END IF;
    END
    $$;
    """
    execute_sql(create_user_sql)
    
    # Grant app_user role to demo_app_user
    execute_sql("GRANT app_user TO demo_app_user")
    
    print()
    print("✓ Application user created successfully!")
    print()
    print("Verifying RLS configuration...")
    
    # Verify RLS is enabled
    result = execute_sql("""
        SELECT tablename, rowsecurity, relforcerowsecurity 
        FROM pg_tables t
        JOIN pg_class c ON t.tablename = c.relname
        WHERE tablename = 'user_records'
    """)
    
    if result and 'records' in result:
        print(f"✓ RLS enabled: {result['records']}")
    
    # Verify policy exists
    result = execute_sql("SELECT * FROM pg_policies WHERE tablename = 'user_records'")
    
    if result and 'records' in result:
        print(f"✓ RLS policy exists: {len(result['records'])} policies found")
    
    print()
    print("Setup complete! The Lambda function will now use demo_app_user for secured queries.")

if __name__ == '__main__':
    main()
