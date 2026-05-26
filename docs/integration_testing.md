# Integration Testing Guide

## Overview

This guide explains how to run end-to-end integration tests for the AI Agent Database Security Demo. The integration test verifies that all components are properly wired together and functioning correctly.

## Prerequisites

1. **CloudFormation Stack Deployed**
   ```bash
   aws cloudformation describe-stacks --stack-name ai-agent-security-demo
   ```
   Stack status should be `CREATE_COMPLETE` or `UPDATE_COMPLETE`.

2. **Python Dependencies Installed**
   ```bash
   pip install -r scripts/requirements.txt
   ```

3. **AWS Credentials Configured**
   ```bash
   aws configure
   # Or set environment variables:
   export AWS_ACCESS_KEY_ID=your_key
   export AWS_SECRET_ACCESS_KEY=your_secret
   export AWS_DEFAULT_REGION=us-east-1
   ```

4. **JWT Keys Generated** (for token generation)
   ```bash
   ./scripts/generate_keypair.sh
   ```

## Running Integration Tests

### Quick Start

Run all integration tests with default settings:

```bash
python3 scripts/integration_test.py
```

### Custom Stack Name or Region

```bash
python3 scripts/integration_test.py --stack-name my-stack --region us-west-2
```

### Command-Line Options

```
--stack-name    CloudFormation stack name (default: ai-agent-security-demo)
--region        AWS region (default: us-east-1)
```

## Test Coverage

The integration test suite verifies the following components:

### 1. JWT Token Validation
- **What it tests**: API Gateway JWT authorizer validates tokens correctly
- **Requirements**: 2.1, 2.2, 2.3, 2.4, 2.5
- **Expected result**: Valid tokens are accepted, invalid tokens are rejected

### 2. Identity Propagation
- **What it tests**: User identity flows from JWT → API Gateway → Lambda
- **Requirements**: 2.2, 2.3
- **Expected result**: Lambda receives correct user_id from JWT claims

### 3. Scoped Credentials
- **What it tests**: Scoped credentials exist in Secrets Manager
- **Requirements**: 3.1, 3.2, 3.3, 3.4, 3.5
- **Expected result**: Credentials contain user_id, DynamoDB role ARN, Aurora credentials

### 4. DynamoDB RLS Enforcement
- **What it tests**: DynamoDB queries return only user's own records
- **Requirements**: 4.1, 4.2, 4.3, 4.4, 4.5
- **Expected result**: All returned records belong to authenticated user

### 5. Risk Profile Calculation
- **What it tests**: Risk profile endpoint calculates exposure percentages
- **Requirements**: 6.1, 6.2, 6.3, 6.4, 6.5
- **Expected result**: Risk reduction ≥90% between vulnerable and secured systems

### 6. CloudWatch Metrics
- **What it tests**: Custom metrics are published to CloudWatch
- **Requirements**: 7.1
- **Expected result**: QueryCount, RecordsReturned, and risk metrics exist

### 7. CloudWatch Alarms
- **What it tests**: Alarms are configured for anomaly detection
- **Requirements**: 7.2, 7.3, 7.4
- **Expected result**: Query volume, large result set, and authentication alarms exist

### 8. CloudWatch Dashboard
- **What it tests**: Dashboard exists and displays metrics
- **Requirements**: 6.3
- **Expected result**: Dashboard contains risk profile and monitoring widgets

### 9. Lambda IAM Permissions
- **What it tests**: Lambda has necessary IAM role and permissions
- **Requirements**: 9.2
- **Expected result**: Lambda role has DynamoDB, Secrets Manager, CloudWatch access

### 10. API Gateway Routes
- **What it tests**: Required API endpoints are configured
- **Requirements**: 9.2
- **Expected result**: /query and /risk-profile endpoints exist

## Test Output

### Successful Test Run

```
======================================================================
AI AGENT DATABASE SECURITY DEMO - INTEGRATION TEST
======================================================================

SETUP: Retrieving Stack Information
✓ Retrieved 11 stack outputs
ℹ API Endpoint: https://abc123.execute-api.us-east-1.amazonaws.com/prod
ℹ DynamoDB Table: demo-user-records
ℹ Aurora Endpoint: demo-cluster.cluster-xyz.us-east-1.rds.amazonaws.com

======================================================================
RUNNING INTEGRATION TESTS
======================================================================

Test 1/10: JWT Token Validation
----------------------------------------------------------------------
ℹ Testing JWT validation...
✓ JWT validation passed
  Status: 200

Test 2/10: Identity Propagation
----------------------------------------------------------------------
ℹ Testing identity propagation...
✓ Identity propagated correctly: test_user_integration
  User ID: test_user_integration

[... additional tests ...]

======================================================================
TEST SUMMARY
======================================================================

Results: 10/10 tests passed

  PASS - JWT Token Validation
  PASS - Identity Propagation
  PASS - Scoped Credentials
  PASS - DynamoDB RLS Enforcement
  PASS - Risk Profile Calculation
  PASS - CloudWatch Metrics
  PASS - CloudWatch Alarms
  PASS - CloudWatch Dashboard
  PASS - Lambda IAM Permissions
  PASS - API Gateway Routes

✓ ALL INTEGRATION TESTS PASSED!

ℹ The system is fully functional and ready for demonstration.

ℹ Next Steps:
  1. Run vulnerable demo: python scripts/run_vulnerable_demo.py
  2. Run secured demo: python scripts/run_secured_demo.py
  3. View CloudWatch dashboard:
     https://console.aws.amazon.com/cloudwatch/...
```

### Failed Test Run

```
Test 3/10: Scoped Credentials
----------------------------------------------------------------------
ℹ Testing scoped credential retrieval...
⚠ Scoped credentials not found for test_user_integration
ℹ Run 'python scripts/generate_scoped_credentials.py' to create them
✗ Credentials not found (expected for fresh deployment)

======================================================================
TEST SUMMARY
======================================================================

Results: 9/10 tests passed

  PASS - JWT Token Validation
  PASS - Identity Propagation
  FAIL - Scoped Credentials
        Credentials not found (expected for fresh deployment)
  [...]

✗ 1 test(s) failed

ℹ Troubleshooting:
  1. Check CloudWatch Logs for Lambda errors
  2. Verify test data exists: python scripts/generate_test_data.py
  3. Generate scoped credentials: python scripts/generate_scoped_credentials.py
  4. Review CloudFormation stack events for deployment issues
```

## Troubleshooting

### Test Fails: "Stack not found"

**Problem**: CloudFormation stack doesn't exist or has wrong name

**Solution**:
```bash
# List all stacks
aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE

# Use correct stack name
python3 scripts/integration_test.py --stack-name your-actual-stack-name
```

### Test Fails: "Scoped credentials not found"

**Problem**: Scoped credentials haven't been generated yet

**Solution**:
```bash
# Generate scoped credentials for test users
python3 scripts/generate_scoped_credentials.py
```

### Test Fails: "No records returned"

**Problem**: DynamoDB table is empty

**Solution**:
```bash
# Generate test data
python3 scripts/generate_test_data.py
```

### Test Fails: "JWT token generation failed"

**Problem**: JWT keys not generated or not in correct location

**Solution**:
```bash
# Generate RSA key pair
./scripts/generate_keypair.sh

# Verify keys exist
ls -la keys/jwt_private_key.pem keys/jwt_public_key.pem
```

### Test Fails: "Lambda timeout"

**Problem**: Lambda function is cold starting or VPC networking is slow

**Solution**:
- Wait a few seconds and retry
- Check Lambda CloudWatch Logs for errors
- Verify VPC NAT Gateway is running
- Increase Lambda timeout in CloudFormation template

### Test Fails: "Aurora connection failed"

**Problem**: Aurora cluster not available or security group misconfigured

**Solution**:
```bash
# Check Aurora cluster status
aws rds describe-db-clusters --db-cluster-identifier demo-cluster

# Verify security group allows Lambda → Aurora traffic
aws ec2 describe-security-groups --filters "Name=group-name,Values=*lambda*"
```

## Pre-Deployment Checklist

Before running integration tests, ensure:

- [ ] CloudFormation stack deployed successfully
- [ ] Python dependencies installed (`pip install -r scripts/requirements.txt`)
- [ ] AWS credentials configured
- [ ] JWT keys generated (`./scripts/generate_keypair.sh`)
- [ ] Test data populated (`python3 scripts/generate_test_data.py`)
- [ ] Scoped credentials created (`python3 scripts/generate_scoped_credentials.py`)

## Post-Test Verification

After successful integration tests:

1. **View CloudWatch Dashboard**
   - Open the dashboard URL from test output
   - Verify metrics are being published
   - Check risk profile widgets

2. **Check CloudWatch Logs**
   ```bash
   aws logs tail /aws/lambda/demo-credential-fetcher --follow
   ```

3. **Verify Alarms**
   ```bash
   aws cloudwatch describe-alarms --alarm-name-prefix demo
   ```

4. **Run Demo Scripts**
   ```bash
   # Test vulnerable system
   python3 scripts/run_vulnerable_demo.py
   
   # Test secured system
   python3 scripts/run_secured_demo.py
   ```

## Continuous Integration

To run integration tests in CI/CD pipeline:

```bash
#!/bin/bash
set -e

# Deploy stack
aws cloudformation deploy \
  --template-file cloudformation/template.yaml \
  --stack-name ai-agent-security-demo \
  --capabilities CAPABILITY_NAMED_IAM

# Wait for stack to be ready
aws cloudformation wait stack-create-complete \
  --stack-name ai-agent-security-demo

# Generate test data
python3 scripts/generate_test_data.py
python3 scripts/generate_scoped_credentials.py

# Run integration tests
python3 scripts/integration_test.py

# Exit with test result
exit $?
```

## Related Documentation

- [Deployment Guide](deployment_guide.md) - How to deploy the CloudFormation stack
- [Architecture](architecture.md) - System architecture and component relationships
- [Troubleshooting](troubleshooting.md) - Common issues and solutions
- [Security Patterns](security_patterns.md) - Security best practices

## Support

If integration tests continue to fail after troubleshooting:

1. Check CloudWatch Logs for detailed error messages
2. Review CloudFormation stack events for deployment issues
3. Verify IAM permissions for your AWS credentials
4. Ensure VPC networking is configured correctly
5. Check AWS service quotas and limits

## Test Maintenance

When adding new features:

1. Add corresponding test method to `IntegrationTest` class
2. Update test count in summary output
3. Document new test in this guide
4. Update requirements verification in test output
