#!/usr/bin/env python3
"""
Aurora Seed Data Script using RDS Data API

This script uses the RDS Data API to seed Aurora PostgreSQL with test data.
Requires boto3 and AWS credentials with rds-data:ExecuteStatement permission.

Usage:
    python database/aurora-seed-rds-data-api.py \
        --cluster-arn <cluster-arn> \
        --secret-arn <secret-arn> \
        --database <database-name>
"""

import boto3
import sys

def seed_aurora_via_rds_data_api(cluster_arn: str, secret_arn: str, database: str):
    """Seed Aurora using RDS Data API."""
    print(f"Seeding Aurora database: {database}")
    print(f"Cluster ARN: {cluster_arn}")
    print(f"Secret ARN: {secret_arn}")
    
    rds_data = boto3.client('rds-data')
    
    # Read SQL file
    with open('database/aurora-seed-data.sql', 'r') as f:
        sql_content = f.read()
    
    # Split into individual statements (simple split on semicolon)
    statements = [s.strip() for s in sql_content.split(';') if s.strip() and not s.strip().startswith('--')]
    
    print(f"\nExecuting {len(statements)} SQL statements...")
    
    for i, statement in enumerate(statements, 1):
        if i % 50 == 0:
            print(f"  Progress: {i}/{len(statements)} statements")
        
        try:
            rds_data.execute_statement(
                resourceArn=cluster_arn,
                secretArn=secret_arn,
                database=database,
                sql=statement
            )
        except Exception as e:
            print(f"\n✗ Error executing statement {i}: {str(e)}")
            print(f"Statement: {statement[:100]}...")
            raise
    
    print(f"\n✓ Successfully executed {len(statements)} SQL statements")
    
    # Verify data
    print("\nVerifying data...")
    response = rds_data.execute_statement(
        resourceArn=cluster_arn,
        secretArn=secret_arn,
        database=database,
        sql="SELECT user_id, COUNT(*) as record_count FROM user_records GROUP BY user_id ORDER BY user_id"
    )
    
    print("\nRecords per persona:")
    for record in response.get('records', []):
        user_id = record[0].get('stringValue', 'unknown')
        count = record[1].get('longValue', 0)
        print(f"  {user_id}: {count} records")

def main():
    if len(sys.argv) < 4:
        print("Usage: python aurora-seed-rds-data-api.py --cluster-arn <arn> --secret-arn <arn> --database <name>")
        sys.exit(1)
    
    cluster_arn = None
    secret_arn = None
    database = 'demo_db'
    
    for i, arg in enumerate(sys.argv):
        if arg == '--cluster-arn' and i + 1 < len(sys.argv):
            cluster_arn = sys.argv[i + 1]
        elif arg == '--secret-arn' and i + 1 < len(sys.argv):
            secret_arn = sys.argv[i + 1]
        elif arg == '--database' and i + 1 < len(sys.argv):
            database = sys.argv[i + 1]
    
    if not cluster_arn or not secret_arn:
        print("Error: --cluster-arn and --secret-arn are required")
        sys.exit(1)
    
    try:
        seed_aurora_via_rds_data_api(cluster_arn, secret_arn, database)
        print("\n✓ Aurora seeding complete!")
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
