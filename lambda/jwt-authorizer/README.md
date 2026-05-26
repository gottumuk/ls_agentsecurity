# JWT Authorizer Lambda Function

This Lambda function validates Cognito JWT tokens for WebSocket API Gateway connections.

## Overview

The JWT authorizer is invoked on the WebSocket `$connect` route to authenticate users before establishing a WebSocket connection. It validates JWT tokens issued by AWS Cognito by:

1. Extracting the token from query string parameters
2. Fetching the signing key from Cognito's JWKS endpoint
3. Verifying the token signature using RS256 algorithm
4. Validating the token's issuer, audience, and expiration
5. Returning an IAM allow policy with user context for downstream Lambda functions

## Requirements

**Validates Requirements:**
- 2.5: Validate JWT tokens from Cognito
- 7.5: Authenticate WebSocket connections

## Environment Variables

The Lambda function requires the following environment variables:

| Variable | Description | Example |
|----------|-------------|---------|
| `COGNITO_REGION` | AWS region where Cognito user pool is deployed | `us-east-1` |
| `USER_POOL_ID` | Cognito user pool ID | `us-east-1_ABC123XYZ` |
| `CLIENT_ID` | Cognito user pool client ID | `1a2b3c4d5e6f7g8h9i0j` |

## Token Format

The authorizer expects a JWT token in the query string parameter `token`:

```
wss://your-api-id.execute-api.us-east-1.amazonaws.com/prod?token=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Expected Token Claims

The JWT token must contain the following claims:

- `sub`: Cognito user UUID (us
ed as `user_id` in context)
- `email`: User's email address
- `cognito:username`: Cognito username
- `custom:user_persona`: Custom attribute for user persona (optional, defaults to "default")
- `exp`: Token expiration timestamp
- `iat`: Token issued at timestamp
- `iss`: Token issuer (must match Cognito user pool)
- `aud`: Token audience (must match client ID)

## Response Format

### Success Response

When authentication succeeds, the authorizer returns an IAM allow policy:

```json
{
  "principalId": "cognito-user-uuid",
  "policyDocument": {
    "Version": "2012-10-17",
    "Statement": [{
      "Action": "execute-api:Invoke",
      "Effect": "Allow",
      "Resource": "arn:aws:execute-api:..."
    }]
  },
  "context": {
    "user_id": "cognito-user-uuid",
    "email": "user@example.com",
    "user_persona": "persona_a",
    "cognito_username": "user@example.com"
  }
}
```

The `context` fields are available to downstream Lambda functions via:
```python
user_id = event['requestContext']['authorizer']['user_id']
email = event['requestContext']['authorizer']['email']
user_persona = event['requestContext']['authorizer']['user_persona']
```

### Failure Response

When authentication fails, the authorizer raises an exception with message "Unauthorized". API Gateway interprets this as an authorization failure and rejects the WebSocket connection with HTTP 401.

## Error Handling

The authorizer handles the following error cases:

| Error | Cause | Response |
|-------|-------|----------|
| No token provided | Missing `token` query parameter | Exception: "Unauthorized: No token provided" |
| Invalid token format | Malformed JWT token | Exception: "Unauthorized: Invalid token format" |
| Invalid signature | Token signature doesn't match JWKS key | Exception: "Unauthorized: Invalid signature" |
| Expired token | Token `exp` claim is in the past | Exception: "Unauthorized: Token expired" |
| Invalid issuer | Token `iss` doesn't match Cognito user pool | Exception: "Unauthorized: Invalid issuer" |
| Invalid audience | Token `aud` doesn't match client ID | Exception: "Unauthorized: Invalid audience" |
| Missing claims | Token missing required claims (`sub`, `exp`, `iat`) | Exception: "Unauthorized: Invalid token claims" |
| Configuration error | Missing environment variables | Exception: "Unauthorized: Server configuration error" |

## Dependencies

The function requires the following Python packages (defined in `lambda/requirements.txt`):

- `PyJWT[crypto]>=2.8.0` - JWT validation with JWKS support
- `cryptography>=41.0.0` - RS256 signature validation

## Testing

### Manual Testing

Run the test script to verify basic functionality:

```bash
cd lambda/jwt-authorizer
python test_authorizer.py
```

This tests:
- Missing token handling
- Invalid token handling
- Missing configuration handling
- Token structure validation

### Integration Testing

To test with real Cognito tokens:

1. Deploy the Lambda function to AWS
2. Configure environment variables in Lambda console
3. Create a Cognito user and sign in to get a JWT token
4. Test WebSocket connection:

```bash
# Install wscat for WebSocket testing
npm install -g wscat

# Connect with token
wscat -c "wss://your-api-id.execute-api.us-east-1.amazonaws.com/prod?token=YOUR_JWT_TOKEN"
```

## Deployment

The Lambda function is deployed as part of the CloudFormation stack:

```yaml
JWTAuthorizerFunction:
  Type: AWS::Lambda::Function
  Properties:
    FunctionName: production-demo-jwt-authorizer
    Runtime: python3.12
    Handler: index.lambda_handler
    Code:
      S3Bucket: !Ref LambdaCodeBucket
      S3Key: jwt-authorizer.zip
    Environment:
      Variables:
        COGNITO_REGION: !Ref AWS::Region
        USER_POOL_ID: !Ref CognitoUserPool
        CLIENT_ID: !Ref CognitoUserPoolClient
    Timeout: 10
    MemorySize: 256
```

## Security Considerations

1. **JWKS Caching**: The PyJWKClient automatically caches signing keys to reduce latency and API calls to Cognito
2. **Token Validation**: All tokens are validated for signature, issuer, audience, and expiration
3. **Error Logging**: All authentication failures are logged to CloudWatch for security monitoring
4. **No Token Storage**: Tokens are never stored, only validated and discarded
5. **Context Propagation**: User context is securely propagated to downstream functions via API Gateway

## Performance

- **Cold Start**: ~500-800ms (includes JWKS fetch)
- **Warm Start**: ~50-100ms (JWKS cached)
- **Memory Usage**: ~100-150 MB
- **Timeout**: 10 seconds (sufficient for JWKS fetch and validation)

## Monitoring

The function logs all authentication attempts to CloudWatch:

```json
{
  "level": "INFO",
  "message": "SUCCESS: Authentication successful for user_id=abc-123, email=user@example.com, persona=persona_a"
}
```

Failed attempts are logged as:

```json
{
  "level": "ERROR",
  "message": "AUTHORIZATION FAILED: Unauthorized: Token expired"
}
```

## References

- [AWS API Gateway WebSocket Authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-websocket-api-lambda-auth.html)
- [AWS Cognito JWT Tokens](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-with-identity-providers.html)
- [PyJWT Documentation](https://pyjwt.readthedocs.io/)
- [JWKS (JSON Web Key Set)](https://auth0.com/docs/secure/tokens/json-web-tokens/json-web-key-sets)
