#!/usr/bin/env python3
"""
JWT Token Generation Utility for AI Agent Database Security Demo

This script generates JWT tokens for testing the identity propagation layer.
Supports creating valid tokens, expired tokens, and invalid signature tokens.

Requirements: 2.1, 2.3
"""

import argparse
import json
import time
from datetime import datetime, timedelta
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
import jwt


class JWTGenerator:
    """Generate JWT tokens for testing purposes."""
    
    def __init__(self, private_key_path=None):
        """
        Initialize JWT generator with RSA key pair.
        
        Args:
            private_key_path: Path to private key PEM file. If None, looks for keys/jwt_private_key.pem
        """
        self.private_key = None
        self.public_key = None
        self.invalid_private_key = None
        self._load_or_generate_keys(private_key_path)
    
    def _load_or_generate_keys(self, private_key_path=None):
        """Load RSA key pairs from file or generate new ones."""
        import os
        
        # Try to load existing private key
        if private_key_path is None:
            # Look for key in keys/ directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            private_key_path = os.path.join(script_dir, '..', 'keys', 'jwt_private_key.pem')
        
        if os.path.exists(private_key_path):
            # Load private key from file
            with open(private_key_path, 'rb') as f:
                self.private_key = serialization.load_pem_private_key(
                    f.read(),
                    password=None,
                    backend=default_backend()
                )
            self.public_key = self.private_key.public_key()
            print(f"Loaded private key from: {private_key_path}")
        else:
            # Generate new key pair if file doesn't exist
            print(f"Private key not found at {private_key_path}, generating new key pair...")
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=default_backend()
            )
            self.private_key = private_key
            self.public_key = private_key.public_key()
        
        # Generate separate key pair for invalid signature testing
        invalid_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        self.invalid_private_key = invalid_private_key
    
    def generate_valid_token(self, user_id, email=None, ttl_seconds=3600, permissions=None):
        """
        Generate a valid JWT token with RS256 signature.
        
        Args:
            user_id: User identifier to include in token claims
            email: Optional email address
            ttl_seconds: Token time-to-live in seconds (default: 3600)
            permissions: Optional list of permissions
        
        Returns:
            JWT token string
        """
        now = int(time.time())
        
        payload = {
            "sub": user_id,
            "user_id": user_id,
            "iat": now,
            "exp": now + ttl_seconds
        }
        
        if email:
            payload["email"] = email
        
        if permissions:
            payload["permissions"] = permissions
        else:
            payload["permissions"] = ["read:own_data", "write:own_data"]
        
        token = jwt.encode(
            payload,
            self.private_key,
            algorithm="RS256"
        )
        
        return token
    
    def generate_expired_token(self, user_id, email=None, expired_seconds_ago=3600):
        """
        Generate an expired JWT token for testing token validation.
        
        Args:
            user_id: User identifier to include in token claims
            email: Optional email address
            expired_seconds_ago: How long ago the token expired (default: 3600)
        
        Returns:
            Expired JWT token string
        """
        now = int(time.time())
        
        payload = {
            "sub": user_id,
            "user_id": user_id,
            "email": email or f"{user_id}@example.com",
            "permissions": ["read:own_data", "write:own_data"],
            "iat": now - expired_seconds_ago - 3600,
            "exp": now - expired_seconds_ago
        }
        
        token = jwt.encode(
            payload,
            self.private_key,
            algorithm="RS256"
        )
        
        return token
    
    def generate_invalid_signature_token(self, user_id, email=None, ttl_seconds=3600):
        """
        Generate a JWT token with invalid signature for testing validation.
        
        Args:
            user_id: User identifier to include in token claims
            email: Optional email address
            ttl_seconds: Token time-to-live in seconds (default: 3600)
        
        Returns:
            JWT token string with invalid signature
        """
        now = int(time.time())
        
        payload = {
            "sub": user_id,
            "user_id": user_id,
            "email": email or f"{user_id}@example.com",
            "permissions": ["read:own_data", "write:own_data"],
            "iat": now,
            "exp": now + ttl_seconds
        }
        
        # Sign with different private key to create invalid signature
        token = jwt.encode(
            payload,
            self.invalid_private_key,
            algorithm="RS256"
        )
        
        return token
    
    def get_public_key_pem(self):
        """
        Get the public key in PEM format for API Gateway configuration.
        
        Returns:
            Public key as PEM-encoded string
        """
        pem = self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        return pem.decode('utf-8')
    
    def decode_token(self, token, verify=True):
        """
        Decode and optionally verify a JWT token.
        
        Args:
            token: JWT token string
            verify: Whether to verify signature (default: True)
        
        Returns:
            Decoded token payload
        """
        if verify:
            decoded = jwt.decode(
                token,
                self.public_key,
                algorithms=["RS256"]
            )
        else:
            decoded = jwt.decode(
                token,
                options={"verify_signature": False}
            )
        
        return decoded


def main():
    """Command-line interface for JWT token generation."""
    parser = argparse.ArgumentParser(
        description="Generate JWT tokens for AI Agent Database Security Demo"
    )
    
    parser.add_argument(
        "--user-id",
        required=True,
        help="User identifier to include in token claims"
    )
    
    parser.add_argument(
        "--email",
        help="Email address to include in token claims"
    )
    
    parser.add_argument(
        "--type",
        choices=["valid", "expired", "invalid"],
        default="valid",
        help="Token type: valid, expired, or invalid signature (default: valid)"
    )
    
    parser.add_argument(
        "--ttl",
        type=int,
        default=3600,
        help="Token time-to-live in seconds (default: 3600)"
    )
    
    parser.add_argument(
        "--expired-ago",
        type=int,
        default=3600,
        help="For expired tokens: how long ago it expired in seconds (default: 3600)"
    )
    
    parser.add_argument(
        "--output-public-key",
        action="store_true",
        help="Output the public key in PEM format for API Gateway configuration"
    )
    
    parser.add_argument(
        "--decode",
        action="store_true",
        help="Decode and display the generated token"
    )
    
    args = parser.parse_args()
    
    generator = JWTGenerator()
    
    # Output public key if requested
    if args.output_public_key:
        print("\n=== Public Key (PEM format) ===")
        print(generator.get_public_key_pem())
        print()
    
    # Generate token based on type
    if args.type == "valid":
        token = generator.generate_valid_token(
            user_id=args.user_id,
            email=args.email,
            ttl_seconds=args.ttl
        )
        print(f"\n=== Valid JWT Token ===")
    elif args.type == "expired":
        token = generator.generate_expired_token(
            user_id=args.user_id,
            email=args.email,
            expired_seconds_ago=args.expired_ago
        )
        print(f"\n=== Expired JWT Token ===")
    else:  # invalid
        token = generator.generate_invalid_signature_token(
            user_id=args.user_id,
            email=args.email,
            ttl_seconds=args.ttl
        )
        print(f"\n=== Invalid Signature JWT Token ===")
    
    print(f"User ID: {args.user_id}")
    if args.email:
        print(f"Email: {args.email}")
    print(f"\nToken:\n{token}")
    
    # Decode token if requested
    if args.decode:
        print(f"\n=== Decoded Token Payload ===")
        try:
            decoded = generator.decode_token(token, verify=(args.type == "valid"))
            print(json.dumps(decoded, indent=2))
            
            # Display expiration info
            exp_timestamp = decoded.get("exp")
            if exp_timestamp:
                exp_datetime = datetime.fromtimestamp(exp_timestamp)
                now = datetime.now()
                if exp_datetime > now:
                    time_until_exp = exp_datetime - now
                    print(f"\nExpires in: {time_until_exp}")
                else:
                    time_since_exp = now - exp_datetime
                    print(f"\nExpired: {time_since_exp} ago")
        except jwt.ExpiredSignatureError:
            print("Token is expired (cannot decode with verification)")
            decoded = generator.decode_token(token, verify=False)
            print(json.dumps(decoded, indent=2))
        except jwt.InvalidSignatureError:
            print("Token has invalid signature (cannot decode with verification)")
            decoded = generator.decode_token(token, verify=False)
            print(json.dumps(decoded, indent=2))
    
    print()


if __name__ == "__main__":
    main()
