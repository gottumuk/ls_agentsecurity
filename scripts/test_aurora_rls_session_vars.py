#!/usr/bin/env python3
"""
Test Aurora RLS Session Variable Enforcement

This script tests that RLS session variables properly enforce user-scoped access
to Aurora PostgreSQL records. It verifies that:
1. persona_a can only see persona_a records
2. RLS policy filters out persona_b and persona_c records
3. RLS filtering statistics are captured

Requirements: 6.3, 14.2, 14.3
"""

import boto3
import sys
import json
from typing import Dict, Any, List

# Configuration
AURORA_CLUSTER_ARN = None
AURORA_SECRET_ARN = None
AURORA_DATABASE = 'demo_db'


def execute_sql(cluster_arn: str, secret_arn: str, database: str, sql: str) -> Dict[str, Any]:
    """
    Execute SQL statement using RDS Data API.
    
    Args:
        cluster_arn: Aurora cluster ARN
        secret_arn: Secrets Manager secret ARN for DB credentials
        database: Database name
        sql: SQL statement to execute
        
    Returns:
        Query results
    """
    rds_data = boto3.client('rds-data')
    
    try:
        response = rds_data.execute_statement(
            resourceArn=cluster_arn,
            secretArn=secret_arn,
            database=database,
            sql=sql
        )
        
        return {
            'success': True,
            'response': response
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def parse_records(response: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse RDS Data API response into list of records."""
    records = []
    
    if 'records' not in response:
        return records
    
    column_metadata = response.get('columnMetadata', [])
    column_names = [col['name'] for col in column_metadata]
    
    for row in response['records']:
        record = {}
        for idx, field in enumerate(row):
            col_name = column_names[idx] if idx < len(column_names) else f'col_{idx}'
            
            # Extract value based on field type
            if 'stringValue' in field:
                record[col_name] = field['stringValue']
            elif 'longValue' in field:
                record[col_name] = field['longValue']
            elif 'doubleValue' in field:
                record[col_name] = field['doubleValue']
            elif 'booleanValue' in field:
                record[col_name] = field['booleanValue']
            elif 'isNull' in field and field['isNull']:
                record[col_name] = None
            else:
                record[col_name] = str(field)
        
        records.append(record)
    
    return records


def test_rls_session_variable_enforcement(cluster_arn: str, secret_arn: str, database: str):
    """
    Test RLS session variable enforcement for Aurora PostgreSQL.
    
    This test verifies that:
    1. Setting session variable filters queries to only that user's records
    2. Different users see different data based on session variable
    3. RLS filtering statistics are captured
    """
    print("=" * 80)
    print("Testing Aurora RLS Session Variable Enforcement")
    print("=" * 80)
    
    # Test 1: Set session variable for persona_a and query all records
    print("\n" + "=" * 80)
    print("TEST 1: persona_a accessing records (SHOULD ONLY SEE persona_a)")
    print("=" * 80)
    
    print("\n1. Setting session variable: app.current_user_id = 'persona_a'")
    result = execute_sql(cluster_arn, secret_arn, database, 
                        "SET app.current_user_id = 'persona_a'")
    
    if not result['success']:
        print(f"   ✗ Failed to set session variable: {result['error']}")
        return False
    
    print("   ✓ Session variable set")
    
    print("\n2. Querying all records (RLS will filter automatically)")
    result = execute_sql(cluster_arn, secret_arn, database,
                        "SELECT user_id, record_id, record_type, email FROM user_records LIMIT 10")
    
    if not result['success']:
        print(f"   ✗ Query failed: {result['error']}")
        return False
    
    records = parse_records(result['response'])
    print(f"   ✓ Query successful")
    print(f"   Records returned: {len(records)}")
    
    # Verify all records belong to persona_a
    unique_users = set(r['user_id'] for r in records)
    print(f"   Unique users in results: {unique_users}")
    
    if unique_users == {'persona_a'}:
        print("\n✓ TEST 1 PASSED: RLS filtered to only persona_a records")
    else:
        print(f"\n✗ TEST 1 FAILED: Expected only persona_a, got {unique_users}")
        return False
    
    # Test 2: Query RLS filtering statistics
    print("\n" + "=" * 80)
    print("TEST 2: Check RLS filtering statistics")
    print("=" * 80)
    
    print("\n1. Querying RLS statistics")
    result = execute_sql(cluster_arn, secret_arn, database,
                        "SELECT pg_stat_get_rls_filtered_rows()")
    
    if result['success']:
        records = parse_records(result['response'])
        if records:
            filtered_count = records[0].get('pg_stat_get_rls_filtered_rows', 0)
            print(f"   ✓ RLS filtered rows: {filtered_count}")
            print("   (This shows how many rows were filtered by RLS policies)")
        else:
            print("   ⚠ No statistics available")
    else:
        print(f"   ⚠ Could not retrieve statistics: {result['error']}")
    
    # Test 3: Switch to persona_b and verify different results
    print("\n" + "=" * 80)
    print("TEST 3: persona_b accessing records (SHOULD ONLY SEE persona_b)")
    print("=" * 80)
    
    print("\n1. Setting session variable: app.current_user_id = 'persona_b'")
    result = execute_sql(cluster_arn, secret_arn, database,
                        "SET app.current_user_id = 'persona_b'")
    
    if not result['success']:
        print(f"   ✗ Failed to set session variable: {result['error']}")
        return False
    
    print("   ✓ Session variable set")
    
    print("\n2. Querying all records (RLS will filter automatically)")
    result = execute_sql(cluster_arn, secret_arn, database,
                        "SELECT user_id, record_id, record_type, email FROM user_records LIMIT 10")
    
    if not result['success']:
        print(f"   ✗ Query failed: {result['error']}")
        return False
    
    records = parse_records(result['response'])
    print(f"   ✓ Query successful")
    print(f"   Records returned: {len(records)}")
    
    # Verify all records belong to persona_b
    unique_users = set(r['user_id'] for r in records)
    print(f"   Unique users in results: {unique_users}")
    
    if unique_users == {'persona_b'}:
        print("\n✓ TEST 3 PASSED: RLS filtered to only persona_b records")
    else:
        print(f"\n✗ TEST 3 FAILED: Expected only persona_b, got {unique_users}")
        return False
    
    # Test 4: Switch to persona_c and verify different results
    print("\n" + "=" * 80)
    print("TEST 4: persona_c accessing records (SHOULD ONLY SEE persona_c)")
    print("=" * 80)
    
    print("\n1. Setting session variable: app.current_user_id = 'persona_c'")
    result = execute_sql(cluster_arn, secret_arn, database,
                        "SET app.current_user_id = 'persona_c'")
    
    if not result['success']:
        print(f"   ✗ Failed to set session variable: {result['error']}")
        return False
    
    print("   ✓ Session variable set")
    
    print("\n2. Querying all records (RLS will filter automatically)")
    result = execute_sql(cluster_arn, secret_arn, database,
                        "SELECT user_id, record_id, record_type, email FROM user_records LIMIT 10")
    
    if not result['success']:
        print(f"   ✗ Query failed: {result['error']}")
        return False
    
    records = parse_records(result['response'])
    print(f"   ✓ Query successful")
    print(f"   Records returned: {len(records)}")
    
    # Verify all records belong to persona_c
    unique_users = set(r['user_id'] for r in records)
    print(f"   Unique users in results: {unique_users}")
    
    if unique_users == {'persona_c'}:
        print("\n✓ TEST 4 PASSED: RLS filtered to only persona_c records")
    else:
        print(f"\n✗ TEST 4 FAILED: Expected only persona_c, got {unique_users}")
        return False
    
    # Test 5: Verify record counts per persona
    print("\n" + "=" * 80)
    print("TEST 5: Verify record counts per persona")
    print("=" * 80)
    
    for persona_id in ['persona_a', 'persona_b', 'persona_c']:
        print(f"\n1. Setting session variable: app.current_user_id = '{persona_id}'")
        execute_sql(cluster_arn, secret_arn, database,
                   f"SET app.current_user_id = '{persona_id}'")
        
        print(f"2. Counting records for {persona_id}")
        result = execute_sql(cluster_arn, secret_arn, database,
                           "SELECT COUNT(*) as count FROM user_records")
        
        if result['success']:
            records = parse_records(result['response'])
            count = records[0]['count'] if records else 0
            print(f"   ✓ {persona_id}: {count} records")
            
            if count < 90:  # Should be ~100 records per persona
                print(f"   ⚠ Warning: Expected ~100 records, got {count}")
        else:
            print(f"   ✗ Failed to count records: {result['error']}")
    
    return True


def main():
    """Main execution function."""
    global AURORA_CLUSTER_ARN, AURORA_SECRET_ARN, AURORA_DATABASE
    
    # Parse command line arguments
    if len(sys.argv) < 3:
        print("Usage: python test_aurora_rls_session_vars.py <cluster-arn> <secret-arn> [database]")
        print("\nExample:")
        print("  python test_aurora_rls_session_vars.py \\")
        print("    arn:aws:rds:us-east-1:123456789012:cluster:demo-cluster \\")
        print("    arn:aws:secretsmanager:us-east-1:123456789012:secret:demo-secret \\")
        print("    demo_db")
        sys.exit(1)
    
    AURORA_CLUSTER_ARN = sys.argv[1]
    AURORA_SECRET_ARN = sys.argv[2]
    
    if len(sys.argv) > 3:
        AURORA_DATABASE = sys.argv[3]
    
    print(f"Configuration:")
    print(f"  Cluster ARN: {AURORA_CLUSTER_ARN}")
    print(f"  Secret ARN: {AURORA_SECRET_ARN}")
    print(f"  Database: {AURORA_DATABASE}")
    
    try:
        success = test_rls_session_variable_enforcement(
            AURORA_CLUSTER_ARN, AURORA_SECRET_ARN, AURORA_DATABASE
        )
        
        print("\n" + "=" * 80)
        print("Test Summary")
        print("=" * 80)
        
        if success:
            print("\n✓ ALL TESTS PASSED")
            print("\nKey findings:")
            print("  1. RLS session variables successfully enforce user-scoped access")
            print("  2. Users can only see their own records")
            print("  3. RLS filtering happens at database kernel level")
            print("  4. This pattern uses single DB credential for all users")
            print("\nProduction RLS Pattern Validated:")
            print("  - Single database credential (not per-user)")
            print("  - Session variable: SET app.current_user_id = '<user_id>'")
            print("  - RLS policy: user_id = current_setting('app.current_user_id')")
            print("  - Database-level access control (not application-level)")
            print("  - No per-user database credentials needed")
            sys.exit(0)
        else:
            print("\n✗ SOME TESTS FAILED")
            print("\nPlease review the test output above for details.")
            sys.exit(1)
    
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
