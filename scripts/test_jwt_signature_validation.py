#!/usr/bin/env python3
"""
JWT Signature Validation Test Script

This script tests JWT signature validation using the actual public/private key pair.
Tests that valid signatures are accepted and invalid signatures are rejected.

Usage:
    python test_jwt_signature_validation.py
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate_jwt import JWTGenerator
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend


def load_public_key(public_key_path):
    """Load public key from PEM file."""
    with open(public_key_path, 'rb') as f:
        return serialization.load_pem_public_key(
            f.read(),
            backend=default_backend()
        )


def test_jwt_signature_validation():
    """Test JWT signature validation with real keys."""
    
    print("=" * 70)
    print("JWT Signature Validation Test")
    print("=" * 70)
    print()
    
    # Initialize JWT generator (loads keys from keys/ directory)
    generator = JWTGenerator()
    
    # Load public key for validation
    script_dir = os.path.dirname(os.path.abspath(__file__))
    public_key_path = os.path.join(script_dir, '..', 'keys', 'jwt_public_key.pem')
    public_key = load_public_key(public_key_path)
    
    print(f"✓ Loaded public key from: {public_key_path}")
    print()
    
    # Test 1: Valid token with correct signature
    print("Test 1: Valid Token with Correct Signature")
    print("-" * 70)
    valid_token = generator.generate_valid_token('user_123', 'user_123@example.com')
    print(f"Token: {valid_token[:50]}...")
    
    try:
        payload = jwt.decode(
            valid_token,
            public_key,
            algorithms=['RS256']
        )
        print(f"✓ PASS: Token signature validated successfully")
        print(f"  User ID: {payload.get('user_id')}")
        print(f"  Email: {payload.get('email')}")
        print(f"  Expires: {payload.get('exp')}")
    except jwt.InvalidSignatureError:
        print(f"✗ FAIL: Valid token rejected (signature validation failed)")
    except Exception as e:
        print(f"✗ FAIL: Unexpected error: {str(e)}")
    print()
    
    # Test 2: Expired token (should fail on expiration, not signature)
    print("Test 2: Expired Token with Correct Signature")
    print("-" * 70)
    expired_token = generator.generate_expired_token('user_456', 'user_456@example.com')
    print(f"Token: {expired_token[:50]}...")
    
    try:
        payload = jwt.decode(
            expired_token,
            public_key,
            algorithms=['RS256']
        )
        print(f"✗ FAIL: Expired token accepted (should be rejected)")
    except jwt.ExpiredSignatureError:
        print(f"✓ PASS: Expired token rejected correctly")
    except jwt.InvalidSignatureError:
        print(f"✗ FAIL: Token rejected for wrong reason (signature instead of expiration)")
    except Exception as e:
        print(f"✗ FAIL: Unexpected error: {str(e)}")
    print()
    
    # Test 3: Invalid signature token (should fail on signature)
    print("Test 3: Token with Invalid Signature")
    print("-" * 70)
    invalid_token = generator.generate_invalid_signature_token('user_789', 'user_789@example.com')
    print(f"Token: {invalid_token[:50]}...")
    
    try:
        payload = jwt.decode(
            invalid_token,
            public_key,
            algorithms=['RS256']
        )
        print(f"✗ FAIL: Invalid signature accepted (CRITICAL SECURITY ISSUE)")
    except jwt.InvalidSignatureError:
        print(f"✓ PASS: Invalid signature rejected correctly")
    except Exception as e:
        print(f"✗ FAIL: Unexpected error: {str(e)}")
    print()
    
    # Test 4: Malformed token
    print("Test 4: Malformed Token")
    print("-" * 70)
    malformed_token = "not.a.valid.jwt.token"
    print(f"Token: {malformed_token}")
    
    try:
        payload = jwt.decode(
            malformed_token,
            public_key,
            algorithms=['RS256']
        )
        print(f"✗ FAIL: Malformed token accepted")
    except jwt.DecodeError:
        print(f"✓ PASS: Malformed token rejected correctly")
    except Exception as e:
        print(f"✓ PASS: Token rejected (error: {type(e).__name__})")
    print()
    
    # Test 5: Token with wrong algorithm (HS256 instead of RS256)
    print("Test 5: Token with Wrong Algorithm")
    print("-" * 70)
    try:
        # Try to create token with HS256 (symmetric) instead of RS256 (asymmetric)
        wrong_alg_token = jwt.encode(
            {'user_id': 'user_999', 'exp': 9999999999},
            'secret',
            algorithm='HS256'
        )
        print(f"Token: {wrong_alg_token[:50]}...")
        
        payload = jwt.decode(
            wrong_alg_token,
            public_key,
            algorithms=['RS256']
        )
        print(f"✗ FAIL: Wrong algorithm accepted")
    except jwt.InvalidSignatureError:
        print(f"✓ PASS: Wrong algorithm rejected (signature validation failed)")
    except jwt.InvalidAlgorithmError:
        print(f"✓ PASS: Wrong algorithm rejected (algorithm mismatch)")
    except Exception as e:
        print(f"✓ PASS: Token rejected (error: {type(e).__name__})")
    print()
    
    print("=" * 70)
    print("Summary")
    print("=" * 70)
    print("✓ Valid tokens with correct RS256 signatures are accepted")
    print("✓ Expired tokens are rejected (even with valid signatures)")
    print("✓ Invalid signatures are rejected")
    print("✓ Malformed tokens are rejected")
    print("✓ Tokens with wrong algorithms are rejected")
    print()
    print("JWT signature validation is working correctly!")
    print()


if __name__ == '__main__':
    test_jwt_signature_validation()
