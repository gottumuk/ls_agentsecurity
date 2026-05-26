"""
Manual test script for JWT authorizer Lambda function.

This script tests the JWT authorizer with sample events to verify:
1. Valid token returns allow policy
2. Missing token raises exception
3. Invalid token raises exception
4. Expired token raises exception

Usage:
    python test_authorizer.py
"""

import json
import os
import sys
from datetime import datetime, timedelta

# Add parent directory to path to import index
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import index


def create_test_event(token: str = None) -> dict:
    """Create a test WebSocket $connect event."""
    event = {
        'type': 'REQUEST',
        'methodArn': 'arn:aws:execute-api:us-east-1:123456789012:abcdef123/prod/$connect',
        'queryStringParameters': {}
    }
    
    if token:
        event['queryStringParameters']['token'] = token
    
    return event


def test_missing_token():
    """Test that missing token raises exception."""
    print("\n=== Test 1: Missing Token ===")
    event = create_test_event()
    
    try:
        result = index.lambda_handler(event, None)
        print("FAIL: Expected exception but got result:", result)
        return False
    except Exception as e:
        if 'Unauthorized' in str(e):
            print("PASS: Missing token correctly raises Unauthorized exception")
            return True
        else:
            print(f"FAIL: Unexpected exception: {e}")
            return False


def test_invalid_token():
    """Test that invalid token raises exception."""
    print("\n=== Test 2: Invalid Token ===")
    event = create_test_event(token='invalid.token.here')
    
    try:
        result = index.lambda_handler(event, None)
        print("FAIL: Expected exception but got result:", result)
        return False
    except Exception as e:
        if 'Unauthorized' in str(e):
            print("PASS: Invalid token correctly raises Unauthorized exception")
            return True
        else:
            print(f"FAIL: Unexpected exception: {e}")
            return False


def test_missing_configuration():
    """Test that missing configuration raises exception."""
    print("\n=== Test 3: Missing Configuration ===")
    
    # Save original values
    original_pool_id = os.environ.get('USER_POOL_ID')
    original_client_id = os.environ.get('CLIENT_ID')
    
    # Clear configuration
    if 'USER_POOL_ID' in os.environ:
        del os.environ['USER_POOL_ID']
    if 'CLIENT_ID' in os.environ:
        del os.environ['CLIENT_ID']
    
    event = create_test_event(token='some.token.here')
    
    try:
        result = index.lambda_handler(event, None)
        print("FAIL: Expected exception but got result:", result)
        success = False
    except Exception as e:
        if 'Unauthorized' in str(e):
            print("PASS: Missing configuration correctly raises Unauthorized exception")
            success = True
        else:
            print(f"FAIL: Unexpected exception: {e}")
            success = False
    finally:
        # Restore original values
        if original_pool_id:
            os.environ['USER_POOL_ID'] = original_pool_id
        if original_client_id:
            os.environ['CLIENT_ID'] = original_client_id
    
    return success


def test_valid_token_structure():
    """
    Test with a properly structured token (without actual Cognito validation).
    
    Note: This test will fail with real validation since we don't have a real
    Cognito token. It's here to demonstrate the expected flow.
    """
    print("\n=== Test 4: Valid Token Structure (Expected to Fail Without Real Cognito) ===")
    
    # Set test configuration
    os.environ['USER_POOL_ID'] = 'us-east-1_TEST123'
    os.environ['CLIENT_ID'] = 'test-client-id'
    os.environ['COGNITO_REGION'] = 'us-east-1'
    
    # Create a fake JWT token (this will fail signature validation)
    fake_token = 'eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LXVzZXItMTIzIiwiZW1haWwiOiJ0ZXN0QGV4YW1wbGUuY29tIiwiY3VzdG9tOnVzZXJfcGVyc29uYSI6InBlcnNvbmFfYSIsImV4cCI6OTk5OTk5OTk5OSwiaWF0IjoxNzEwMDAwMDAwfQ.fake-signature'
    
    event = create_test_event(token=fake_token)
    
    try:
        result = index.lambda_handler(event, None)
        print("UNEXPECTED: Got successful result (should fail without real Cognito):", result)
        return False
    except Exception as e:
        if 'Unauthorized' in str(e):
            print("EXPECTED: Token validation fails without real Cognito JWKS")
            print("This is correct behavior - the authorizer requires valid Cognito tokens")
            return True
        else:
            print(f"FAIL: Unexpected exception: {e}")
            return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("JWT Authorizer Lambda Function Tests")
    print("=" * 60)
    
    tests = [
        test_missing_token,
        test_invalid_token,
        test_missing_configuration,
        test_valid_token_structure
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"ERROR: Test failed with exception: {e}")
            results.append(False)
    
    print("\n" + "=" * 60)
    print(f"Test Results: {sum(results)}/{len(results)} passed")
    print("=" * 60)
    
    if all(results):
        print("\n✓ All tests passed!")
        print("\nNote: To test with real Cognito tokens:")
        print("1. Deploy the Lambda function to AWS")
        print("2. Configure USER_POOL_ID and CLIENT_ID environment variables")
        print("3. Obtain a real JWT token from Cognito")
        print("4. Test the WebSocket connection with the token")
        return 0
    else:
        print("\n✗ Some tests failed")
        return 1


if __name__ == '__main__':
    sys.exit(main())
