# JWT Authorizer Configuration

## Overview

The JWT authorizer validates JWT tokens with RS256 signatures and extracts user identity for propagation to downstream services.

## Current Implementation Status

### CloudFormation Embedded Lambda (Current)

The JWT authorizer Lambda function embedded in `cloudformation/template.yaml` currently implements **structure-only validation** without signature verification. This is documented in the code with a TODO comment.

**What it validates:**
- ✅ Token format (3 parts: header.payload.signature)
- ✅ RS256 algorithm in header
- ✅ Token expiration (exp claim)
- ✅ Token expiration window (max 3600 seconds)
- ✅ Required claims (user_id, exp, iat)
- ❌ **Signature verification (NOT IMPLEMENTED)**

**Why signature verification is missing:**
- CloudFormation inline Lambda functions cannot easily include external dependencies (PyJWT, cryptography)
- Lambda Layers would need to be created and uploaded separately
- For demo purposes, structure validation provides basic security

### Standalone Lambda Function (Recommended for Production)

A complete implementation with signature verification is available in `lambda/jwt_authorizer.py`.

**What it validates:**
- ✅ Token format
- ✅ RS256 algorithm
- ✅ Token expiration
- ✅ Token expiration window
- ✅ Required claims
- ✅ **RS256 signature verification using PyJWT**

## Security Implications

### Demo Environment (Current)
- Structure-only validation is acceptable for demonstration purposes
- Tokens are generated and validated within the same controlled environment
- No external token issuers
- Risk: An attacker could forge tokens with valid structure but invalid signatures

### Production Environment (Required)
- **Signature verification is MANDATORY** (Requirement 2.1)
- Must use the standalone Lambda function with PyJWT library
- Public key must be configured via environment variable or Secrets Manager
- Prevents token forgery attacks

## Deployment Options

### Option 1: Keep Structure-Only Validation (Demo Only)

**Use case:** Quick demo, controlled environment, no external access

**Steps:**
1. Deploy CloudFormation template as-is
2. Use `scripts/generate_jwt.py` to create test tokens
3. Tokens will be validated for structure only

**Limitations:**
- Does not meet Requirement 2.1 (signature validation)
- Not suitable for production
- Vulnerable to token forgery

### Option 2: Deploy with Signature Verification (Production)

**Use case:** Production deployment, external access, security-critical

**Steps:**

1. **Create Lambda Layer with dependencies:**
   ```bash
   cd lambda_layer
   pip install -r requirements.txt -t python/
   zip -r jwt-layer.zip python/
   ```

2. **Upload Lambda Layer to AWS:**
   ```bash
   aws lambda publish-layer-version \
     --layer-name jwt-validation-layer \
     --zip-file fileb://jwt-layer.zip \
     --compatible-runtimes python3.12
   ```

3. **Package Lambda function:**
   ```bash
   cd lambda
   zip jwt_authorizer.zip jwt_authorizer.py
   ```

4. **Create Lambda function:**
   ```bash
   aws lambda create-function \
     --function-name demo-jwt-authorizer \
     --runtime python3.12 \
     --handler jwt_authorizer.lambda_handler \
     --role arn:aws:iam::ACCOUNT_ID:role/demo-lambda-execution-role \
     --zip-file fileb://jwt_authorizer.zip \
     --layers arn:aws:lambda:REGION:ACCOUNT_ID:layer:jwt-validation-layer:1 \
     --environment Variables="{TOKEN_EXPIRATION_SECONDS=3600,JWT_PUBLIC_KEY=$(cat ../scripts/public_key.pem)}"
   ```

5. **Update API Gateway authorizer to use new Lambda function**

## Generating Public/Private Key Pair

For production deployment with signature verification:

```bash
# Generate private key
openssl genrsa -out private_key.pem 2048

# Extract public key
openssl rsa -in private_key.pem -pubout -out public_key.pem

# Store private key securely (for token generation)
# Store public key in Lambda environment variable (for token validation)
```

## Testing JWT Validation

### Test with Structure-Only Validation

```bash
# Generate valid token
python3 scripts/generate_jwt.py --user-id user_123 --email user@example.com --type valid

# Test locally
python3 scripts/test_jwt_authorizer.py
```

### Test with Signature Verification

```bash
# Set public key environment variable
export JWT_PUBLIC_KEY=$(cat public_key.pem)

# Generate valid token with private key
python3 scripts/generate_jwt.py --user-id user_123 --email user@example.com --type valid

# Generate invalid signature token (should be rejected)
python3 scripts/generate_jwt.py --user-id user_123 --email user@example.com --type invalid

# Test against deployed Lambda
aws lambda invoke \
  --function-name demo-jwt-authorizer \
  --payload '{"authorizationToken":"Bearer TOKEN_HERE","methodArn":"arn:aws:execute-api:us-east-1:123456789012:abcdef123/prod/POST/query"}' \
  response.json
```

## Requirement Compliance

| Requirement | Structure-Only | With Signature Verification |
|-------------|----------------|----------------------------|
| 2.1: Validate JWT signature | ❌ NOT MET | ✅ MET |
| 2.2: Reject invalid tokens | ⚠️ PARTIAL | ✅ MET |
| 2.3: Extract user_id | ✅ MET | ✅ MET |
| 2.4: Enforce expiration | ✅ MET | ✅ MET |
| 2.5: Log authentication | ✅ MET | ✅ MET |

## Recommendations

1. **For Demo/Livestream:** Use structure-only validation (current CloudFormation implementation)
   - Faster deployment
   - No Lambda Layer complexity
   - Acceptable for controlled demo environment

2. **For Production:** Deploy with signature verification (standalone Lambda function)
   - Meets all security requirements
   - Prevents token forgery
   - Industry best practice

3. **For Documentation:** Clearly document that signature verification is disabled in demo
   - Add warning in presentation
   - Explain why it's acceptable for demo
   - Show how to enable for production

## Next Steps

To complete Checkpoint 4 (Verify Identity Propagation):

1. **Decision Required:** Choose deployment option (structure-only vs. signature verification)
2. **If structure-only:** Document limitation and proceed with checkpoint
3. **If signature verification:** Deploy Lambda Layer and standalone function
4. **Run tests:** Verify JWT validation works correctly
5. **Mark checkpoint complete:** Once validation is confirmed working
