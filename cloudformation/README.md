# CloudFormation Infrastructure

This directory contains the CloudFormation templates and deployment scripts for the Production AI Agent Security Demo.

## Architecture

The infrastructure uses a **nested stack architecture** for modularity and maintainability:

```
main-stack.yaml
├── network-stack.yaml (VPC, Subnets, NAT Gateway, Security Groups)
├── cognito-stack.yaml (User Pool, Client, Domain)
└── database-stack.yaml (DynamoDB + IAM Session Tags, Aurora + RLS)
```

## Directory Structure

```
cloudformation/
├── main-stack.yaml              # Main CloudFormation stack
├── nested-stacks/               # Nested stack templates
│   ├── network-stack.yaml       # VPC and networking resources
│   ├── cognito-stack.yaml       # Cognito user pool and client
│   └── database-stack.yaml      # DynamoDB and Aurora PostgreSQL
├── parameters/                  # Environment-specific parameters
│   ├── dev-parameters.json      # Development environment
│   └── prod-parameters.json     # Production environment
├── scripts/                     # Deployment automation scripts
│   ├── deploy.sh                # Deploy CloudFormation stacks
│   ├── teardown.sh              # Delete CloudFormation stacks
│   └── setup-database.sh        # Initialize Aurora schema and RLS
└── README.md                    # This file
```

## Prerequisites

1. **AWS CLI** installed and configured with appropriate credentials
2. **PostgreSQL client** (psql) for database setup
3. **jq** for JSON parsing in scripts
4. **Bash** shell (Linux/macOS or WSL on Windows)

## Deployment Steps

### 1. Create S3 Bucket for Templates

The nested stack templates need to be stored in S3. The deployment script will create the bucket if it doesn't exist.

```bash
# Choose a unique bucket name
export TEMPLATES_BUCKET="my-cfn-templates-$(date +%s)"
```

### 2. Deploy Infrastructure

```bash
# Deploy to development environment
cd cloudformation/scripts
chmod +x *.sh
./deploy.sh dev us-east-1 $TEMPLATES_BUCKET

# Deploy to production environment
./deploy.sh prod us-east-1 $TEMPLATES_BUCKET
```

The deployment script will:
1. Create/verify S3 bucket for templates
2. Upload nested stack templates to S3
3. Validate CloudFormation templates
4. Deploy the main stack with nested stacks
5. Wait for stack creation to complete
6. Display stack outputs

**Expected deployment time:** 15-20 minutes

### 3. Setup Database Schema and RLS

After the CloudFormation stack is deployed, initialize the Aurora database:

```bash
# Setup database for development environment
./setup-database.sh dev us-east-1

# Setup database for production environment
./setup-database.sh prod us-east-1
```

This script will:
1. Retrieve Aurora endpoint and credentials from CloudFormation outputs
2. Execute `database/aurora_schema.sql` to create tables
3. Execute `database/rls_policies.sql` to enable RLS and create policies
4. Verify RLS is enabled

### 4. Verify Deployment

Check that all resources were created successfully:

```bash
# List all stacks
aws cloudformation list-stacks --region us-east-1

# Get stack outputs
aws cloudformation describe-stacks \
    --stack-name ai-agent-security-demo-dev \
    --region us-east-1 \
    --query 'Stacks[0].Outputs' \
    --output table
```

## Stack Outputs

After deployment, the following outputs are available:

| Output | Description |
|--------|-------------|
| `VPCId` | VPC ID for the demo environment |
| `CognitoUserPoolId` | Cognito User Pool ID |
| `CognitoUserPoolClientId` | Cognito User Pool Client ID |
| `DynamoDBTableName` | DynamoDB table name |
| `DynamoDBTableArn` | DynamoDB table ARN |
| `AuroraClusterEndpoint` | Aurora PostgreSQL cluster endpoint |
| `AuroraSecretArn` | Secrets Manager ARN for Aurora credentials |

## Configuration

### Environment Parameters

Edit the parameter files in `parameters/` to customize your deployment:

**Development (`dev-parameters.json`):**
- Lower query volume thresholds
- Smaller instance sizes (if needed)
- Development email addresses

**Production (`prod-parameters.json`):**
- Production query volume thresholds
- Production-grade instance sizes
- Production email addresses

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `DemoEnvironment` | Environment name (dev/prod) | `dev` |
| `DynamoDBTableName` | DynamoDB table name | `dev-user-records` |
| `AuroraClusterName` | Aurora cluster identifier | `dev-demo-cluster` |
| `AuroraDatabaseName` | Database name | `demo_db` |
| `QueryVolumeThreshold` | CloudWatch alarm threshold | `50` (dev), `100` (prod) |
| `AlarmEmailAddress` | Email for alarm notifications | `dev-team@example.com` |
| `TemplatesBucketName` | S3 bucket for nested templates | (required) |

## Resources Created

### Network Stack
- VPC (10.0.0.0/16)
- 2 Public Subnets (10.0.1.0/24, 10.0.2.0/24)
- 2 Private Subnets (10.0.11.0/24, 10.0.12.0/24)
- Internet Gateway
- NAT Gateway (for private subnet internet access)
- Route Tables
- Security Groups (Lambda, Aurora, ALB)

### Cognito Stack
- User Pool with email sign-in
- Custom attribute: `user_persona`
- Password policy (min 8 chars, uppercase, lowercase, numbers)
- User Pool Client with OAuth flows
- User Pool Domain for Hosted UI

### Database Stack
- **DynamoDB Table:**
  - Partition key: `user_id`
  - Sort key: `record_id`
  - Point-in-time recovery enabled
  - Encryption at rest (KMS)
  - IAM role with session tag-based access control
  
- **Aurora PostgreSQL:**
  - Engine version: 16.1
  - Instance class: db.t4g.medium
  - Deployed in private subnets
  - Encryption at rest
  - CloudWatch log exports enabled
  - Credentials stored in Secrets Manager

## Teardown

To delete all resources:

```bash
# Delete development environment
./teardown.sh dev us-east-1

# Delete production environment
./teardown.sh prod us-east-1
```

**Warning:** This will permanently delete all data. Make sure to backup any important data before running teardown.

## Troubleshooting

### Stack Creation Failed

1. Check CloudFormation events:
```bash
aws cloudformation describe-stack-events \
    --stack-name ai-agent-security-demo-dev \
    --region us-east-1 \
    --max-items 20
```

2. Common issues:
   - **Insufficient permissions:** Ensure your AWS credentials have permissions to create VPC, RDS, DynamoDB, Cognito, and IAM resources
   - **Resource limits:** Check AWS service quotas (VPCs, Elastic IPs, etc.)
   - **Bucket name conflict:** Choose a unique S3 bucket name

### Database Connection Failed

1. Verify Aurora cluster is available:
```bash
aws rds describe-db-clusters \
    --db-cluster-identifier dev-demo-cluster \
    --region us-east-1
```

2. Check security group rules allow connections from your IP
3. Verify credentials in Secrets Manager

### Template Validation Failed

1. Validate templates locally:
```bash
aws cloudformation validate-template \
    --template-body file://main-stack.yaml \
    --region us-east-1
```

2. Check YAML syntax and indentation
3. Verify all required parameters are provided

## Cost Estimation

Approximate monthly costs for running this demo (us-east-1):

| Resource | Cost |
|----------|------|
| Aurora PostgreSQL (db.t4g.medium, 1 instance) | ~$50-70 |
| DynamoDB (on-demand, low usage) | ~$1-5 |
| NAT Gateway | ~$32 |
| Cognito (first 50,000 MAUs free) | $0 |
| Secrets Manager (2 secrets) | ~$0.80 |
| CloudWatch Logs | ~$1-5 |
| **Total** | **~$85-113/month** |

**Note:** Costs vary based on usage. For demo purposes, consider tearing down resources when not in use.

## Security Considerations

1. **Secrets Management:** Aurora credentials are stored in AWS Secrets Manager
2. **Network Isolation:** Aurora is deployed in private subnets with no public access
3. **Encryption:** All data is encrypted at rest (DynamoDB KMS, Aurora encryption)
4. **IAM Policies:** Least privilege access with session tag-based controls
5. **RLS Enforcement:** Row-Level Security enforced at database kernel level

## Next Steps

After infrastructure deployment:

1. **Deploy Lambda Functions:** Implement Phase 2 tasks (JWT authorizer, agent handler)
2. **Setup API Gateway:** Implement Phase 3 tasks (WebSocket API)
3. **Deploy Web UI:** Implement Phase 4 tasks (React application)
4. **Seed Test Data:** Create test users and records for demo
5. **Configure Monitoring:** Set up CloudWatch dashboards and alarms

## Support

For issues or questions:
1. Check CloudFormation events for error messages
2. Review AWS service quotas and limits
3. Verify IAM permissions
4. Consult AWS documentation for specific services
