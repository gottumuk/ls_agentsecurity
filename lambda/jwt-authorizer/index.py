"""
JWT Authorizer Lambda Function for WebSocket API Gateway

This Lambda function validates Cognito JWT tokens on WebSocket $connect route.
It fetches signing keys from Cognito JWKS endpoint and validates token signature,
issuer, audience, and expiration.

Requirements: 2.5, 7.5
"""

import json
import os
from typing import Dict, Any
import jwt
from jwt import PyJWKClient
from jwt.exceptions import (
    ExpiredSignatureError,
    InvalidSignatureError,
    InvalidAudienceError,
    InvalidIssuerError,
    DecodeError,
    InvalidTokenError
)


# Initialize JWKS client (reused across invocations)
COGNITO_REGION = os.environ.get('COGNITO_REGION', 'us-east-1')
USER_POOL_ID = os.environ.get('USER_POOL_ID', '')
CLIENT_ID = os.environ.get('CLIENT_ID', '')

# Construct JWKS URL from Cognito user pool
JWKS_URL = f'https://cognito-idp.{COGNITO_REGION}.amazonaws.com/{USER_POOL_ID}/.well-known/jwks.json'
ISSUER = f'https://cognito-idp.{COGNITO_REGION}.amazonaws.com/{USER_POOL_ID}'

# Initialize PyJWKClient for fetching signing keys
jwks_client = None
if USER_POOL_ID:
    jwks_client = PyJWKClient(JWKS_URL)


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    WebSocket JWT Authorizer Lambda function.
    
    Validates Cognito JWT tokens on WebSocket $connect route:
    1. Extract token from query string parameter
    2. Get signing key from Cognito JWKS endpoint
    3. Verify token signature, issuer, audience, and expiration
    4. Return IAM allow policy with user context (user_id, email, user_persona)
    5. Raise exception for invalid tokens
    
    Requirements:
    - 2.5: Validate JWT tokens from Cognito
    - 7.5: Authenticate WebSocket connections
    
    Event Structure:
    {
        "type": "REQUEST",
        "methodArn": "arn:aws:execute-api:...",
        "queryStringParameters": {
            "token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9..."
        }
    }
    """
    try:
        # Extract token from query string parameters
        query_params = event.get('queryStringParameters') or {}
        token = query_params.get('token', '')
        
        if not token:
            print("ERROR: No token provided in query string")
            raise Exception('Unauthorized: No token provided')
        
        # Validate environment configuration
        if not USER_POOL_ID or not CLIENT_ID:
            print("ERROR: USER_POOL_ID or CLIENT_ID not configured")
            raise Exception('Unauthorized: Server configuration error')
        
        if not jwks_client:
            print("ERROR: JWKS client not initialized")
            raise Exception('Unauthorized: Server configuration error')
        
        # Get signing key from Cognito JWKS endpoint
        try:
            signing_key = jwks_client.get_signing_key_from_jwt(token)
        except Exception as e:
            print(f"ERROR: Failed to get signing key from JWKS: {str(e)}")
            raise Exception('Unauthorized: Invalid token')
        
        # Verify and decode token
        # This validates:
        # - Signature using the public key from JWKS
        # - Issuer matches Cognito user pool
        # - Audience matches client ID
        # - Token has not expired
        try:
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=['RS256'],
                audience=CLIENT_ID,
                issuer=ISSUER,
                options={
                    'verify_signature': True,
                    'verify_exp': True,
                    'verify_aud': True,
                    'verify_iss': True,
                    'require': ['exp', 'iat', 'sub']
                }
            )
        except ExpiredSignatureError:
            print("ERROR: Token has expired")
            raise Exception('Unauthorized: Token expired')
        except InvalidSignatureError:
            print("ERROR: Invalid token signature")
            raise Exception('Unauthorized: Invalid signature')
        except InvalidAudienceError:
            print("ERROR: Invalid audience")
            raise Exception('Unauthorized: Invalid audience')
        except InvalidIssuerError:
            print("ERROR: Invalid issuer")
            raise Exception('Unauthorized: Invalid issuer')
        except DecodeError as e:
            print(f"ERROR: Token decode error: {str(e)}")
            raise Exception('Unauthorized: Invalid token format')
        except InvalidTokenError as e:
            print(f"ERROR: Invalid token: {str(e)}")
            raise Exception('Unauthorized: Invalid token')
        
        # Extract user context from token claims
        user_id = payload.get('sub')  # Cognito user UUID
        email = payload.get('email', '')
        cognito_username = payload.get('cognito:username', '')
        
        # Extract custom user_persona attribute if present
        user_persona = payload.get('custom:user_persona', 'default')
        
        if not user_id:
            print("ERROR: Token missing 'sub' claim")
            raise Exception('Unauthorized: Invalid token claims')
        
        # Log successful authentication
        print(f"SUCCESS: Authentication successful for user_id={user_id}, email={email}, persona={user_persona}")
        
        # Return IAM allow policy with user context
        # The context fields will be available to downstream Lambda functions
        # via event['requestContext']['authorizer']
        policy = {
            'principalId': user_id,
            'policyDocument': {
                'Version': '2012-10-17',
                'Statement': [{
                    'Action': 'execute-api:Invoke',
                    'Effect': 'Allow',
                    'Resource': event['methodArn']
                }]
            },
            'context': {
                'user_id': user_id,
                'email': email,
                'user_persona': user_persona,
                'cognito_username': cognito_username
            }
        }
        
        return policy
        
    except Exception as e:
        # Log the error and raise exception to deny access
        # API Gateway interprets exceptions as authorization failures
        error_message = str(e)
        print(f"AUTHORIZATION FAILED: {error_message}")
        
        # For WebSocket authorizers, we must raise an exception to deny access
        # Returning a Deny policy is not sufficient
        raise Exception('Unauthorized')


def generate_deny_policy(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate IAM deny policy.
    
    Note: For WebSocket authorizers, raising an exception is preferred over
    returning a Deny policy, as it provides clearer error handling.
    """
    return {
        'principalId': 'user',
        'policyDocument': {
            'Version': '2012-10-17',
            'Statement': [{
                'Action': 'execute-api:Invoke',
                'Effect': 'Deny',
                'Resource': event['methodArn']
            }]
        }
    }
