> **⚠️ Disclaimer**: This project is provided as-is for educational and demonstration purposes only. It is **not officially supported by Amazon Web Services (AWS)** and does not represent official AWS guidance, best practices documentation, or endorsed solutions. Use at your own risk. See [DISCLAIMER.md](DISCLAIMER.md) for full details.

# AI Agent Database Security Demo

A comprehensive demonstration system showcasing prompt injection vulnerabilities in AI agents accessing production databases and architectural patterns for implementing database-level guardrails using AWS services.

**Key Insight**: The safest data leak is the one that is architecturally impossible.

## Overview

This demo illustrates the security vulnerabilities of AI agents that rely on prompt-based access controls and provides a secured implementation using:

- **Identity Propagation**: JWT validation at API Gateway
- **Scoped Credentials**: Per-user database credentials from AWS Secrets Manager
- **Row-Level Security (RLS)**: Database-enforced data isolation for DynamoDB and Aurora PostgreSQL
- **Monitoring & Alarms**: CloudWatch-based anomaly detection

### Architecture Comparison

**Vulnerable System**:
```
User → API Gateway → Lambda → AI Agent (God-mode credentials) → Database
```
- Single set of credentials with full database access
- Security relies on system prompts
- Prompt injection bypasses all controls

**Secured System**:
```
User → API Gateway (JWT validation) → Lambda (scoped credentials) → Database (RLS enforcement)
```
- Per-user credential scoping
- Database-level access controls
- Prompt injection cannot bypass architectural constraints

## Prerequisites

- AWS Account with appropriate permissions
- AWS CLI configured (`aws configure`)
- Python 3.12 or higher
- Git

### Required AWS Permissions

Your AWS user/role needs permissions to create:
- CloudFormation stacks
- VPC, subnets, security groups, NAT Gateway
- API Gateway REST APIs
- Lambda functions
- DynamoDB tables
- RDS Aurora clusters
- Secrets Manager secrets
- CloudWatch alarms and dashboards
- IAM roles and policies
- SNS topics

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ai-agent-database-security-demo
```

### 2. Deploy Infrastructure

```bash
# Deploy CloudFormation stack
aws cloudformation create-stack \
  --stack-name ai-agent-security-demo \
  --template-body file://cloudformation/template.yaml \
  --parameters file://cloudformation/parameters.json \
  --capabilities CAPABILITY_NAMED_IAM \
  --region us-east-1

# Wait for stack creation (takes ~15 minutes)
aws cloudformation wait stack-create-complete \
  --stack-name ai-agent-security-demo \
  --region us-east-1

# Get stack outputs
aws cloudformation describe-stacks \
  --stack-name ai-agent-security-demo \
  --region us-east-1 \
  --query 'Stacks[0].Outputs'
```

### 3. Configure Environment Variables

```bash
# Export API endpoint from CloudFormation outputs
export API_ENDPOINT=$(aws cloudformation describe-stacks \
  --stack-name ai-agent-security-demo \
  --region us-east-1 \
  --query 'Stacks[0].Outputs[?OutputKey==`ApiGatewayEndpoint`].OutputValue' \
  --output text)

export AURORA_ENDPOINT=$(aws cloudformation describe-stacks \
  --stack-name ai-agent-security-demo \
  --region us-east-1 \
  --query 'Stacks[0].Outputs[?OutputKey==`AuroraClusterEndpoint`].OutputValue' \
  --output text)

export DYNAMODB_TABLE=$(aws cloudformation describe-stacks \
  --stack-name ai-agent-security-demo \
  --region us-east-1 \
  --query 'Stacks[0].Outputs[?OutputKey==`DynamoDBTableName`].OutputValue' \
  --output text)
```

### 4. Initialize Database Schemas

```bash
# Install Python dependencies
pip install -r lambda/requirements.txt

# Create Aurora schema and RLS policies
python scripts/initialize_aurora.py

# Generate test data
python scripts/generate_test_data.py
```

### 5. Generate JWT Tokens

```bash
# Generate JWT signing keys
python scripts/generate_jwt.py --generate-keys

# Create test user tokens
python scripts/generate_jwt.py --user-id user_001 --email user001@example.com
```

### 6. Generate Scoped Credentials

```bash
# Create per-user scoped credentials in Secrets Manager
python scripts/generate_scoped_credentials.py --users user_001,user_002,user_003
```

### 7. Run Demonstrations

```bash
# Demonstrate vulnerable system (prompt injection succeeds)
python scripts/run_vulnerable_demo.py --test all-attacks

# Demonstrate secured system (prompt injection fails)
python scripts/run_secured_demo.py --test all-attacks

# Calculate risk profile
python scripts/calculate_risk_profile.py --database dynamodb
python scripts/calculate_risk_profile.py --database aurora

# Test CloudWatch alarms
python scripts/test_alarms.py --alarm query-volume
python scripts/test_alarms.py --alarm large-result-set
```

## Project Structure

```
ai-agent-database-security-demo/
├── README.md                          # This file
├── cloudformation/
│   ├── template.yaml                  # Infrastructure as Code
│   └── parameters.json                # Stack parameters
├── lambda/
│   ├── vulnerable_agent.py            # Vulnerable implementation
│   ├── secured_agent.py               # Secured implementation
│   ├── credential_fetcher.py          # Scoped credential retrieval
│   ├── jwt_authorizer.py              # JWT validation
│   ├── risk_calculator.py             # Risk profile calculation
│   └── requirements.txt               # Python dependencies
├── database/
│   ├── aurora_schema.sql              # Aurora table definitions
│   └── rls_policies.sql               # Row-Level Security policies
├── scripts/
│   ├── generate_jwt.py                # JWT token generation
│   ├── generate_scoped_credentials.py # Credential provisioning
│   ├── generate_test_data.py          # Sample data creation
│   ├── run_vulnerable_demo.py         # Vulnerable system demo
│   ├── run_secured_demo.py            # Secured system demo
│   ├── test_dynamodb_rls.py           # DynamoDB RLS tests
│   ├── test_aurora_rls.py             # Aurora RLS tests
│   ├── test_alarms.py                 # CloudWatch alarm tests
│   └── simulate_exfiltration.py       # Anomaly simulation
├── docs/
│   ├── architecture.md                # System architecture
│   ├── security_patterns.md           # Reusable patterns
│   ├── deployment_guide.md            # Detailed deployment
│   └── troubleshooting.md             # Common issues
└── demo/
    ├── demo_script.md                 # Livestream script
    ├── prompt_injections.txt          # Attack patterns
    └── QUICK_REFERENCE.md             # Quick commands
```

## Key Features

### 1. Vulnerable System Demonstration

Shows how prompt injection attacks bypass prompt-based security:

```bash
python scripts/run_vulnerable_demo.py --test baseline
python scripts/run_vulnerable_demo.py --test all-attacks
```

**Result**: Unauthorized access to PII from multiple users despite system prompts.

### 2. Secured System with RLS

Demonstrates database-level guardrails preventing unauthorized access:

```bash
python scripts/run_secured_demo.py --test baseline
python scripts/run_secured_demo.py --test all-attacks
```

**Result**: Zero unauthorized records returned, even with prompt injection.

### 3. Risk Profile Calculation

Quantifies data exposure before and after implementing guardrails:

```bash
# Calculate exposure for DynamoDB
curl -X GET "$API_ENDPOINT/risk-profile?database=dynamodb" \
  -H "Authorization: Bearer $JWT_TOKEN"

# Calculate exposure for Aurora
curl -X GET "$API_ENDPOINT/risk-profile?database=aurora" \
  -H "Authorization: Bearer $JWT_TOKEN"
```

**Expected Result**: >90% reduction in data exposure.

### 4. CloudWatch Monitoring

Real-time anomaly detection with configurable alarms:

- **Query Volume Alarm**: Triggers when user exceeds 100 requests/minute
- **Large Result Set Alarm**: Triggers when query returns >1000 records
- **Failed Authentication Alarm**: Triggers on >10 failed auth attempts/minute
- **Credential Fetch Anomaly**: Triggers on >200 credential fetches/minute

View dashboard:
```bash
# Get dashboard URL from CloudFormation outputs
aws cloudformation describe-stacks \
  --stack-name ai-agent-security-demo \
  --query 'Stacks[0].Outputs[?OutputKey==`DashboardURL`].OutputValue' \
  --output text
```

## Testing

### Unit Tests

```bash
# Run all unit tests
python -m pytest lambda/tests/ -v

# Run specific test modules
python -m pytest lambda/tests/test_credential_fetcher.py -v
python -m pytest lambda/tests/test_jwt_validation.py -v
```

### Integration Tests

```bash
# Test complete flow
python scripts/integration_test.py

# Test DynamoDB RLS
python scripts/test_dynamodb_rls.py

# Test Aurora RLS
python scripts/test_aurora_rls.py
```

### Property-Based Tests

```bash
# Run property tests (requires hypothesis)
python -m pytest lambda/tests/test_properties.py -v --hypothesis-show-statistics
```

## Troubleshooting

### Stack Creation Fails

**Issue**: CloudFormation stack creation fails with resource errors.

**Solution**:
1. Check AWS service quotas (VPC limits, RDS limits)
2. Verify IAM permissions include `CAPABILITY_NAMED_IAM`
3. Check CloudFormation events for specific error:
   ```bash
   aws cloudformation describe-stack-events \
     --stack-name ai-agent-security-demo \
     --max-items 20
   ```

### API Gateway Returns 401 Unauthorized

**Issue**: All API requests return 401 status.

**Solution**:
1. Verify JWT token is not expired:
   ```bash
   python scripts/generate_jwt.py --decode $JWT_TOKEN
   ```
2. Regenerate token if expired:
   ```bash
   JWT_TOKEN=$(python scripts/generate_jwt.py --user-id user_001 --email user001@example.com)
   ```
3. Verify Authorization header format: `Bearer <token>`

### Lambda Function Timeout

**Issue**: Lambda execution exceeds 30-second timeout.

**Solution**:
1. Check Aurora connectivity from Lambda (VPC configuration)
2. Verify security group allows Lambda → Aurora traffic on port 5432
3. Check CloudWatch logs for connection errors:
   ```bash
   aws logs tail /aws/lambda/demo-credential-fetcher --follow
   ```

### Database Connection Fails

**Issue**: Lambda cannot connect to Aurora cluster.

**Solution**:
1. Verify Lambda is in VPC private subnets
2. Check security group rules allow inbound on port 5432
3. Verify Aurora endpoint is correct:
   ```bash
   aws rds describe-db-clusters \
     --db-cluster-identifier demo-cluster \
     --query 'DBClusters[0].Endpoint'
   ```
4. Test connectivity from Lambda:
   ```bash
   python scripts/test_aurora_connectivity.py
   ```

### CloudWatch Alarm Doesn't Trigger

**Issue**: Alarms remain in INSUFFICIENT_DATA state.

**Solution**:
1. Verify custom metrics are being published:
   ```bash
   aws cloudwatch list-metrics \
     --namespace demo/AIAgentSecurity
   ```
2. Check metric data points:
   ```bash
   aws cloudwatch get-metric-statistics \
     --namespace demo/AIAgentSecurity \
     --metric-name QueryCount \
     --start-time 2024-01-01T00:00:00Z \
     --end-time 2024-01-01T23:59:59Z \
     --period 60 \
     --statistics Sum
   ```
3. Manually trigger alarm for testing:
   ```bash
   python scripts/test_alarms.py --alarm query-volume --force
   ```

### Scoped Credentials Not Found

**Issue**: Lambda logs show "Credentials not found for user".

**Solution**:
1. Verify secret exists in Secrets Manager:
   ```bash
   aws secretsmanager list-secrets \
     --filters Key=name,Values=db-creds-
   ```
2. Create missing credentials:
   ```bash
   python scripts/generate_scoped_credentials.py --user-id user_001
   ```
3. Verify Lambda has `secretsmanager:GetSecretValue` permission

For more troubleshooting guidance, see [docs/troubleshooting.md](docs/troubleshooting.md).

## Cleanup

To avoid ongoing AWS charges, delete all resources:

```bash
# Delete CloudFormation stack (removes most resources)
aws cloudformation delete-stack \
  --stack-name ai-agent-security-demo \
  --region us-east-1

# Wait for deletion to complete
aws cloudformation wait stack-delete-complete \
  --stack-name ai-agent-security-demo \
  --region us-east-1

# Manually delete Secrets Manager secrets (have 7-day recovery window)
aws secretsmanager list-secrets \
  --filters Key=name,Values=db-creds- \
  --query 'SecretList[].Name' \
  --output text | \
  xargs -I {} aws secretsmanager delete-secret --secret-id {} --force-delete-without-recovery

# Delete CloudWatch log groups
aws logs delete-log-group --log-group-name /aws/lambda/demo-credential-fetcher
aws logs delete-log-group --log-group-name /aws/lambda/demo-jwt-authorizer
```

## Documentation

- [Architecture Overview](docs/architecture.md) - System design and component descriptions
- [Security Patterns](docs/security_patterns.md) - Reusable patterns for AI agent security
- [Deployment Guide](docs/deployment_guide.md) - Detailed deployment instructions
- [Troubleshooting Guide](docs/troubleshooting.md) - Common issues and solutions

## Demo Presentation

This system was designed for a 60-minute Twitch livestream demonstration. See [demo/demo_script.md](demo/demo_script.md) for the complete presentation script with timing and talking points.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## Disclaimer

This project is provided as-is for educational and demonstration purposes only. It is **not officially supported by Amazon Web Services (AWS)** and does not represent official AWS guidance, best practices documentation, or endorsed solutions. Use at your own risk. No warranties or guarantees of any kind are provided.

See [DISCLAIMER.md](DISCLAIMER.md) for full details.

## Acknowledgments

This demo was created to educate developers on the critical security considerations when building AI agents that access production databases. Special thanks to the AWS security team for guidance on best practices.

## Contact

For questions or feedback, please open an issue in this repository.
