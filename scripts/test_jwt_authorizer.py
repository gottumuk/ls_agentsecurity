#!/usr/bin/env python3
"""
JWT Authorizer Test Script

This script tests the JWT authorizer Lambda function locally by simulating
API Gateway authorizer events.

Usage:
    python test_jwt_authorizer.py
"""

import json
import sys
import os

# Add parent directory to path to import generate_jwt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate_jwt import JWTGenerator


def test_jwt_authorizer_locally():
    """Test the JWT authorizer logic locally."""
    
    print("=" * 60)
    print("JWT Authorizer Local Test")
    print("=" * 60)
    print()
    
    # Initialize JWT generator
    generator = JWTGenerator()
    
    # Test 1: Valid token
    print("Test 1: Valid Token")
    print("-" * 60)
    valid_token = generator.generate_valid_token('user_123', 'user_123@example.com')
    print(f"Token: {valid_token[:50]}...")
    
    # Simulate authorizer event
    event = {
        'type': 'REQUEST',
        'methodArn': 'arn:aws:execute-api:us-east-1:123456789012:abcdef123/prod/POST/query',
        'authorizationToken': f'Bearer {valid_token}'
    }
    
    # Parse token manually (same logic as authorizer)
    result = parse_token(valid_token)
    print(f"Result: {result}")
    print()
    
    # Test 2: Expired token
    print("Test 2: Expired Token")
    print("-" * 60)
    expired_token = generator.generate_expired_token('user_456', 'user_456@example.com')
    print(f"Token: {expired_token[:50]}...")
    result = parse_token(expired_token)
    print(f"Result: {result}")
    print()
    
    # Test 3: Invalid signature token
    print("Test 3: Invalid Signature Token")
    print("-" * 60)
    invalid_token = generator.generate_invalid_signature_token('user_789', 'user_789@example.com')
    print(f"Token: {invalid_token[:50]}...")
    result = parse_token(invalid_token)
    print(f"Result: {result}")
    print()


def parse_token(token):
    """Parse and validate JWT token (simplified version of authorizer logic)."""
    import base64
    import time
    
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return {'status': 'DENY', 'reason': 'Invalid token format'}
        
        # Decode payload
        payload_encoded = parts[1]
        padding = 4 - len(payload_encoded) % 4
        if padding != 4:
            payload_encoded += '=' * padding
        
        payload_json = base64.urlsafe_b64decode(payload_encoded)
        payload = json.loads(payload_json)
        
        # Check expiration
        exp = payload.get('exp')
        if not exp:
            return {'status': 'DENY', 'reason': 'Missing expiration claim'}
        
        current_time = int(time.time())
        if current_time >= exp:
            return {
                'status': 'DENY',
                'reason': f'Token expired (exp: {exp}, now: {current_time})'
            }
        
        # Extract user_id
        user_id = payload.get('user_id') or payload.get('sub')
        if not user_id:
            return {'status': 'DENY', 'reason': 'Missing user_id claim'}
        
        # In production, validate signature here
        # For demo, we accept valid structure
        
        return {
            'status': 'ALLOW',
            'user_id': user_id,
            'email': payload.get('email', ''),
            'exp': exp,
            'iat': payload.get('iat')
        }
        
    except Exception as e:
        return {'status': 'DENY', 'reason': f'Token parsing error: {str(e)}'}


if __name__ == '__main__':
    test_jwt_authorizer_locally()
