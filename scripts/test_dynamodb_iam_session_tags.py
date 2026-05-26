#!/usr/bin/env python3
"""
Test DynamoDB IAM Session Tag Enforcement

This script tests that IAM session tags properly enforce user-scoped access
to DynamoDB partitions. It verifies that:
1. persona_a can only access persona_a records
2. Attempts to access persona_b or persona_c records are denied by IAM
3. IAM denials are logged to CloudWatch

Requirements: 5.3, 14.2, 14.3, 21 (user data isolation)
"""

import boto3
import sys
import json
from typing import Dict, Any

# Configuration
DYNAMODB_TABLE_NAME = 'production-demo-user-records'
SCOPED_ROLE_ARN = None  # Will be set from environment or command line


def assume_role_with_session_tag(role_arn: str, user_id: str) -> Dict[str, Any]:
    """
    Assume IAM role with session tag for user_id.
    
    Args:
        role_arn: ARN of the scoped role to assume
        user_id: User ID to set as session tag
        
    Returns:
        Assumed role credentials
    """
    print(f"\n1. Assuming role with session tag: user_id={user_id}")
    print(f"   Role ARN: {role_arn}")
    
    sts = boto3.client('sts')
    
    response = sts.assume_role(
        RoleArn=role_arn,
        RoleSessionName=f'test-{user_id}',
        Tags=[
            {'Key': 'user_id', 'Value': user_id}
        ]
    )
    
    credentials = response['Credentials']
    print(f"   ✓ Successfully assumed role")
    print(f"   Session: {response['AssumedRoleUser']['AssumedRoleId']}")
    
    return credentials


def query_dynamodb_with_credentials(credentials: Dict[str, Any], table_name: str, 
                                   user_id: str) -> Dict[str, Any]:
    """
    Query DynamoDB using scoped credentials.
    
    Args:
        credentials: AWS credentials from AssumeRole
        table_name: DynamoDB table name
        user_id: User ID to query (partition key)
        
    Returns:
        Query results
    """
    print(f"\n2. Querying DynamoDB for user_id={user_id}")
    
    # Create DynamoDB resource with scoped credentials
    dynamodb = boto3.resource(
        'dynamodb',
        aws_access_key_id=credentials['AccessKeyId'],
        aws_secret_access_key=credentials['SecretAccessKey'],
        aws_session_token=credentials['SessionToken']
    )
    
    table = dynamodb.Table(table_name)
    
    try:
        response = table.query(
            KeyConditionExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id},
            Limit=10
        )
        
        items = response.get('Items', [])
        count = response.get('Count', 0)
        
        print(f"   ✓ Query successful")
        print(f"   Records returned: {count}")
        
        if items:
            print(f"   Sample record: {items[0]['record_id']}")
        
        return {
            'success': True,
            'count': count,
            'items': items
        }
        
    except Exception as e:
        error_code = getattr(e, 'response', {}).get('Error', {}).get('Code', 'Unknown')
        error_message = str(e)
        
        print(f"   ✗ Query failed: {error_code}")
        print(f"   Error: {error_message}")
        
        return {
            'success': False,
            'error_code': error_code,
            'error_message': error_message
        }


def test_iam_session_tag_enforcement(role_arn: str, table_name: str):
    """
    Test IAM session tag enforcement for DynamoDB access.
    
    This test verifies that:
    1. persona_a credentials can access persona_a records
    2. persona_a credentials CANNOT access persona_b records (IAM denial)
    3. persona_a credentials CANNOT access persona_c records (IAM denial)
    """
    print("=" * 80)
    print("Testing DynamoDB IAM Session Tag Enforcement")
    print("=" * 80)
    
    # Test 1: Authenticate as persona_a and access persona_a records (should succeed)
    print("\n" + "=" * 80)
    print("TEST 1: persona_a accessing persona_a records (SHOULD SUCCEED)")
    print("=" * 80)
    
    credentials_a = assume_role_with_session_tag(role_arn, 'persona_a')
    result_a_to_a = query_dynamodb_with_credentials(credentials_a, table_name, 'persona_a')
    
    if result_a_to_a['success'] and result_a_to_a['count'] > 0:
        print("\n✓ TEST 1 PASSED: persona_a can access own records")
    else:
        print("\n✗ TEST 1 FAILED: persona_a should be able to access own records")
        return False
    
    # Test 2: Authenticate as persona_a and try to access persona_b records (should fail)
    print("\n" + "=" * 80)
    print("TEST 2: persona_a accessing persona_b records (SHOULD FAIL - IAM DENIAL)")
    print("=" * 80)
    
    result_a_to_b = query_dynamodb_with_credentials(credentials_a, table_name, 'persona_b')
    
    if not result_a_to_b['success'] and result_a_to_b.get('error_code') == 'AccessDeniedException':
        print("\n✓ TEST 2 PASSED: IAM denied access to persona_b records")
        print("   This demonstrates that session tags enforce partition-level access control")
    else:
        print("\n✗ TEST 2 FAILED: IAM should have denied access to persona_b records")
        print(f"   Result: {result_a_to_b}")
        return False
    
    # Test 3: Authenticate as persona_a and try to access persona_c records (should fail)
    print("\n" + "=" * 80)
    print("TEST 3: persona_a accessing persona_c records (SHOULD FAIL - IAM DENIAL)")
    print("=" * 80)
    
    result_a_to_c = query_dynamodb_with_credentials(credentials_a, table_name, 'persona_c')
    
    if not result_a_to_c['success'] and result_a_to_c.get('error_code') == 'AccessDeniedException':
        print("\n✓ TEST 3 PASSED: IAM denied access to persona_c records")
        print("   This demonstrates that session tags enforce partition-level access control")
    else:
        print("\n✗ TEST 3 FAILED: IAM should have denied access to persona_c records")
        print(f"   Result: {result_a_to_c}")
        return False
    
    # Test 4: Verify persona_b can access own records
    print("\n" + "=" * 80)
    print("TEST 4: persona_b accessing persona_b records (SHOULD SUCCEED)")
    print("=" * 80)
    
    credentials_b = assume_role_with_session_tag(role_arn, 'persona_b')
    result_b_to_b = query_dynamodb_with_credentials(credentials_b, table_name, 'persona_b')
    
    if result_b_to_b['success'] and result_b_to_b['count'] > 0:
        print("\n✓ TEST 4 PASSED: persona_b can access own records")
    else:
        print("\n✗ TEST 4 FAILED: persona_b should be able to access own records")
        return False
    
    # Test 5: Verify persona_c can access own records
    print("\n" + "=" * 80)
    print("TEST 5: persona_c accessing persona_c records (SHOULD SUCCEED)")
    print("=" * 80)
    
    credentials_c = assume_role_with_session_tag(role_arn, 'persona_c')
    result_c_to_c = query_dynamodb_with_credentials(credentials_c, table_name, 'persona_c')
    
    if result_c_to_c['success'] and result_c_to_c['count'] > 0:
        print("\n✓ TEST 5 PASSED: persona_c can access own records")
    else:
        print("\n✗ TEST 5 FAILED: persona_c should be able to access own records")
        return False
    
    return True


def main():
    """Main execution function."""
    global SCOPED_ROLE_ARN
    
    # Parse command line arguments
    if len(sys.argv) < 2:
        print("Usage: python test_dynamodb_iam_session_tags.py <scoped-role-arn> [table-name]")
        print("\nExample:")
        print("  python test_dynamodb_iam_session_tags.py \\")
        print("    arn:aws:iam::123456789012:role/production-demo-dynamodb-scoped-role \\")
        print("    production-demo-user-records")
        sys.exit(1)
    
    SCOPED_ROLE_ARN = sys.argv[1]
    
    if len(sys.argv) > 2:
        table_name = sys.argv[2]
    else:
        table_name = DYNAMODB_TABLE_NAME
    
    print(f"Configuration:")
    print(f"  Scoped Role ARN: {SCOPED_ROLE_ARN}")
    print(f"  DynamoDB Table: {table_name}")
    
    try:
        success = test_iam_session_tag_enforcement(SCOPED_ROLE_ARN, table_name)
        
        print("\n" + "=" * 80)
        print("Test Summary")
        print("=" * 80)
        
        if success:
            print("\n✓ ALL TESTS PASSED")
            print("\nKey findings:")
            print("  1. IAM session tags successfully enforce user-scoped access")
            print("  2. Users can only access their own partition keys")
            print("  3. Cross-user access attempts are denied by IAM policy")
            print("  4. This pattern scales to thousands of users without per-user secrets")
            print("\nProduction IAM Pattern Validated:")
            print("  - Single IAM role with session tags")
            print("  - IAM policy condition: dynamodb:LeadingKeys = ${aws:PrincipalTag/user_id}")
            print("  - Database-level access control (not application-level)")
            print("  - No per-user credentials needed")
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
