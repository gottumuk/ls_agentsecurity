# Troubleshooting Guide

This guide provides solutions to common issues encountered when deploying and running the AI Agent Database Security Demo.

## Table of Contents

- [CloudFormation Stack Issues](#cloudformation-stack-issues)
- [API Gateway Issues](#api-gateway-issues)
- [Lambda Function Issues](#lambda-function-issues)
- [Database Connection Issues](#database-connection-issues)
- [Credential Retrieval Issues](#credential-retrieval-issues)
- [CloudWatch Alarm Issues](#cloudwatch-alarm-issues)
- [JWT Token Issues](#jwt-token-issues)
- [Performance Issues](#performance-issues)
- [Debugging Tools](#debugging-tools)

---

## CloudFormation Stack Issues

### Issue: Stack Creation Fails with "Insufficient IAM Permissions"

**Symptoms**:
```
An error occurred (InsufficientCapabilitiesException) when calling the CreateStack operation:
Requires capabilities : [CAPABILITY_NAMED_IAM]
```

**Solution**:
Add `--capabilities CAPABILITY_NAMED_IAM` to the create-stack command:

```bash
aws cloudformation create-stack \
  --stack-name ai-agent-security-demo \
  --template-body file://cloudformation/template.yaml \
  --parameters file://cloudformation/parameters.json \
  --capabilities CAPABILITY_NAMED_IAM \
  --region us-east-1
```

### Issue: Stack Creation Fails with "Service Quota Exceeded"

**Symptoms**:
```
Resource creation cancelled, the maximum number of VPCs has been reached.
```

**Solution**:
1. Check current VPC usage:
```bash
aws ec2 describe-vpcs --region us-east-1 --query 'Vpcs[*].VpcId'
```

2. Delete unused VPCs or request quota increase:
```bash
aws service-quotas request-service-quota-increase \
  --service-code vpc \
  --quota-code L-F678F1CE \
  --desired-value 10
```

3. Alternatively, deploy to a different region with available capacity.

### Issue: Stack Creation Fails with "Resource Already Exists"

**Symptoms**:
```
demo-user-records already exists
```

**Solution**:
Change the resource name in `cloudformation/parameters.json`:

```json
{
  "ParameterKey": "DynamoDBTableName",
  "ParameterValue": "demo-user-records-v2"
}
```

### Issue: Stack Stuck in "CREATE_IN_PROGRESS" State

**Symptoms**:
Stack creation takes longer than 20 minutes.

**Solution**:
1. Check stack events for errors:
```bash
aws cloudformation describe-stack-events \
  --stack-name ai-agent-security-demo \
  --region us-east-1 \
  --max-items 20 \
  --query 'StackEvents[?ResourceStatus==`CREATE_FAILED`]'
```

2. Common causes:
   - Aurora cluster creation (takes 10-15 minutes)
   - NAT Gateway creation (takes 5-10 minutes)
   - VPC endpoint creation (takes 5-10 minutes)

3. If stuck for >30 minutes, cancel and retry:
```bash
aws cloudformation cancel-update-stack \
  --stack-name ai-agent-security-demo \
  --region us-east-1
```

---

## API Gateway Issues

### Issue: API Returns 401 Unauthorized for All Requests

**Symptoms**:
```bash
curl -X POST "$API_ENDPOINT/query" \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json"

# Response:
{"message":"Unauthorized"}
```

**Solution**:
1. Verify JWT token is not expired:
```bash
python scripts/generate_jwt.py --decode $JWT_TOKEN
```

2. Check token expiration time:
```python
import jwt
import time

decoded = jwt.decode(JWT_TOKEN, options={"verify_signature": False})
exp = decoded['exp']
current_time = int(time.time())

if current_time >= exp:
    print(f"Token expired {current_time - exp} seconds ago")
else:
    print(f"Token valid for {exp - current_time} more seconds")
```

3. Regenerate token:
```bash
JWT_TOKEN=$(python scripts/generate_jwt.py \
  --user-id user_001 \
  --email user001@example.com \
  --private-key keys/jwt_private_key.pem)
```

4. Verify Authorization header format:
```bash
# Correct format:
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...

# Incorrect formats:
Authorization: eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...  # Missing "Bearer"
Authorization: Bearer: eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...  # Extra colon
```

### Issue: API Returns 403 Forbidden

**Symptoms**:
```json
{"Message":"User is not authorized to access this resource"}
```

**Solution**:
1. Check JWT authorizer configuration:
```bash
aws apigateway get-authorizers \
  --rest-api-id $(aws cloudformation describe-stacks \
    --stack-name ai-agent-security-demo \
    --query 'Stacks[0].Outputs[?OutputKey==`ApiGatewayId`].OutputValue' \
    --output text) \
  --region us-east-1
```

2. Verify authorizer Lambda has correct permissions:
```bash
aws lambda get-policy \
  --function-name demo-jwt-authorizer \
  --region us-east-1
```

3. Check CloudWatch logs for authorizer errors:
```bash
aws logs tail /aws/lambda/demo-jwt-authorizer --follow
```

### Issue: API Returns 500 Internal Server Error

**Symptoms**:
```json
{"message":"Internal server error"}
```

**Solution**:
1. Check Lambda function logs:
```bash
aws logs tail /aws/lambda/demo-credential-fetcher --follow
```

2. Common causes:
   - Lambda timeout (increase timeout to 30 seconds)
   - Database connection failure (check VPC configuration)
   - Missing environment variables (verify Lambda configuration)
   - Credential retrieval failure (check Secrets Manager)

3. Test Lambda function directly:
```bash
aws lambda invoke \
  --function-name demo-credential-fetcher \
  --payload '{"requestContext":{"authorizer":{"user_id":"user_001"}}}' \
  --region us-east-1 \
  response.json

cat response.json
```

---

## Lambda Function Issues

### Issue: Lambda Function Timeout

**Symptoms**:
```
Task timed out after 30.00 seconds
```

**Solution**:
1. Check Lambda timeout configuration:
```bash
aws lambda get-function-configuration \
  --function-name demo-credential-fetcher \
  --region us-east-1 \
  --query 'Timeout'
```

2. Increase timeout if needed:
```bash
aws lambda update-function-configuration \
  --function-name demo-credential-fetcher \
  --timeout 60 \
  --region us-east-1
```

3. Common causes:
   - Aurora connection timeout (check VPC configuration)
   - Secrets Manager API latency (implement caching)
   - Large result sets (implement pagination)

### Issue: Lambda Cannot Connect to Aurora

**Symptoms**:
```
psycopg2.OperationalError: could not connect to server: Connection timed out
```

**Solution**:
1. Verify Lambda is in VPC private subnets:
```bash
aws lambda get-function-configuration \
  --function-name demo-credential-fetcher \
  --region us-east-1 \
  --query 'VpcConfig'
```

2. Check security group rules:
```bash
# Get Lambda security group
LAMBDA_SG=$(aws lambda get-function-configuration \
  --function-name demo-credential-fetcher \
  --region us-east-1 \
  --query 'VpcConfig.SecurityGroupIds[0]' \
  --output text)

# Get Aurora security group
AURORA_SG=$(aws rds describe-db-clusters \
  --db-cluster-identifier demo-cluster \
  --region us-east-1 \
  --query 'DBClusters[0].VpcSecurityGroups[0].VpcSecurityGroupId' \
  --output text)

# Verify Aurora security group allows inbound from Lambda
aws ec2 describe-security-groups \
  --group-ids $AURORA_SG \
  --region us-east-1 \
  --query 'SecurityGroups[0].IpPermissions'
```

3. Add security group rule if missing:
```bash
aws ec2 authorize-security-group-ingress \
  --group-id $AURORA_SG \
  --protocol tcp \
  --port 5432 \
  --source-group $LAMBDA_SG \
  --region us-east-1
```

4. Verify Aurora endpoint is correct:
```bash
aws rds describe-db-clusters \
  --db-cluster-identifier demo-cluster \
  --region us-east-1 \
  --query 'DBClusters[0].Endpoint'
```

### Issue: Lambda Out of Memory

**Symptoms**:
```
Runtime exited with error: signal: killed
Runtime.ExitError
```

**Solution**:
1. Check current memory configuration:
```bash
aws lambda get-function-configuration \
  --function-name demo-credential-fetcher \
  --region us-east-1 \
  --query 'MemorySize'
```

2. Increase memory allocation:
```bash
aws lambda update-function-configuration \
  --function-name demo-credential-fetcher \
  --memory-size 1024 \
  --region us-east-1
```

3. Monitor memory usage in CloudWatch:
```bash
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name MemoryUtilization \
  --dimensions Name=FunctionName,Value=demo-credential-fetcher \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 300 \
  --statistics Maximum \
  --region us-east-1
```

---

## Database Connection Issues

### Issue: Cannot Connect to Aurora from Local Machine

**Symptoms**:
```bash
psql -h $AURORA_ENDPOINT -U demo_admin -d demo_db
# psql: could not connect to server: Connection timed out
```

**Solution**:
Aurora is deployed in private subnets and not publicly accessible. Options:

**Option 1: Use Lambda to Execute SQL**
```bash
# Create Lambda function to execute SQL
aws lambda invoke \
  --function-name demo-credential-fetcher \
  --payload '{"sql":"SELECT COUNT(*) FROM user_records"}' \
  response.json
```

**Option 2: Use EC2 Bastion Host**
```bash
# Launch EC2 instance in public subnet
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t2.micro \
  --key-name your-key-pair \
  --subnet-id <public-subnet-id> \
  --security-group-ids <bastion-sg-id>

# SSH to bastion and connect to Aurora
ssh -i your-key.pem ec2-user@<bastion-ip>
psql -h $AURORA_ENDPOINT -U demo_admin -d demo_db
```

**Option 3: Enable Temporary Public Access (NOT RECOMMENDED FOR PRODUCTION)**
```bash
# Modify Aurora cluster to allow public access
aws rds modify-db-cluster \
  --db-cluster-identifier demo-cluster \
  --publicly-accessible \
  --region us-east-1
```

### Issue: DynamoDB Access Denied

**Symptoms**:
```
botocore.exceptions.ClientError: An error occurred (AccessDeniedException) when calling the Query operation
```

**Solution**:
1. Verify Lambda execution role has DynamoDB permissions:
```bash
aws iam get-role-policy \
  --role-name demo-lambda-execution-role \
  --policy-name DynamoDBAccess \
  --region us-east-1
```

2. Check IAM policy includes required actions:
```json
{
  "Effect": "Allow",
  "Action": [
    "dynamodb:Query",
    "dynamodb:GetItem",
    "dynamodb:PutItem"
  ],
  "Resource": "arn:aws:dynamodb:*:*:table/demo-user-records"
}
```

3. Verify table name is correct:
```bash
aws dynamodb describe-table \
  --table-name demo-user-records \
  --region us-east-1
```

---

## Credential Retrieval Issues

### Issue: Credentials Not Found in Secrets Manager

**Symptoms**:
```
ResourceNotFoundException: Secrets Manager can't find the specified secret: db-creds-user_001
```

**Solution**:
1. List existing secrets:
```bash
aws secretsmanager list-secrets \
  --filters Key=name,Values=db-creds- \
  --region us-east-1 \
  --query 'SecretList[*].Name'
```

2. Create missing credentials:
```bash
python scripts/generate_scoped_credentials.py --user-id user_001
```

3. Verify secret creation:
```bash
aws secretsmanager describe-secret \
  --secret-id db-creds-user_001 \
  --region us-east-1
```

### Issue: Credentials Expired

**Symptoms**:
```
CredentialExpiredError: Credentials expired for user_001
```

**Solution**:
1. Check credential expiration:
```bash
aws secretsmanager get-secret-value \
  --secret-id db-creds-user_001 \
  --region us-east-1 \
  --query 'SecretString' \
  --output text | jq '.expires_at'
```

2. Regenerate credentials:
```bash
python scripts/generate_scoped_credentials.py \
  --user-id user_001 \
  --force-regenerate
```

3. Implement credential caching in Lambda to reduce Secrets Manager calls:
```python
# Cache credentials for 5 minutes
cache = {}
cache_ttl = 300

def get_credentials(user_id):
    cache_key = f"creds_{user_id}"
    if cache_key in cache:
        cached_entry = cache[cache_key]
        if time.time() < cached_entry['cache_expires_at']:
            return cached_entry['credentials']
    
    # Fetch from Secrets Manager
    credentials = fetch_from_secrets_manager(user_id)
    cache[cache_key] = {
        'credentials': credentials,
        'cache_expires_at': time.time() + cache_ttl
    }
    return credentials
```

### Issue: Secrets Manager API Throttling

**Symptoms**:
```
ThrottlingException: Rate exceeded
```

**Solution**:
1. Implement exponential backoff:
```python
import time
from botocore.exceptions import ClientError

def get_secret_with_retry(secret_id, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = secrets_manager.get_secret_value(SecretId=secret_id)
            return response
        except ClientError as e:
            if e.response['Error']['Code'] == 'ThrottlingException':
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    time.sleep(wait_time)
                else:
                    raise
            else:
                raise
```

2. Implement credential caching (see above)

3. Request Secrets Manager quota increase:
```bash
aws service-quotas request-service-quota-increase \
  --service-code secretsmanager \
  --quota-code L-9D1D3F9B \
  --desired-value 10000
```

---

## CloudWatch Alarm Issues

### Issue: Alarms Stuck in "INSUFFICIENT_DATA" State

**Symptoms**:
CloudWatch alarm shows "INSUFFICIENT_DATA" status.

**Solution**:
1. Verify custom metrics are being published:
```bash
aws cloudwatch list-metrics \
  --namespace demo/AIAgentSecurity \
  --region us-east-1
```

2. Check metric data points:
```bash
aws cloudwatch get-metric-statistics \
  --namespace demo/AIAgentSecurity \
  --metric-name QueryCount \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 60 \
  --statistics Sum \
  --region us-east-1
```

3. Generate test data to trigger metrics:
```bash
# Execute multiple queries to generate metrics
for i in {1..10}; do
  curl -X POST "$API_ENDPOINT/query" \
    -H "Authorization: Bearer $JWT_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"query":"Show my records","database":"dynamodb"}'
  sleep 1
done
```

4. Wait 5-10 minutes for metrics to appear in CloudWatch.

### Issue: Alarms Not Triggering

**Symptoms**:
Alarm threshold exceeded but alarm doesn't trigger.

**Solution**:
1. Check alarm configuration:
```bash
aws cloudwatch describe-alarms \
  --alarm-names demo-high-query-volume \
  --region us-east-1
```

2. Verify evaluation periods and threshold:
```json
{
  "Threshold": 100,
  "EvaluationPeriods": 2,
  "Period": 60
}
```
This means: Alarm triggers if metric exceeds 100 for 2 consecutive 1-minute periods.

3. Manually set alarm state for testing:
```bash
aws cloudwatch set-alarm-state \
  --alarm-name demo-high-query-volume \
  --state-value ALARM \
  --state-reason "Manual test" \
  --region us-east-1
```

4. Check SNS subscription status:
```bash
aws sns list-subscriptions-by-topic \
  --topic-arn <alarm-topic-arn> \
  --region us-east-1
```

### Issue: SNS Notifications Not Received

**Symptoms**:
Alarm triggers but no email notification received.

**Solution**:
1. Verify SNS subscription is confirmed:
```bash
aws sns list-subscriptions-by-topic \
  --topic-arn <alarm-topic-arn> \
  --region us-east-1 \
  --query 'Subscriptions[*].[Protocol,Endpoint,SubscriptionArn]'
```

2. Check email spam folder for confirmation email.

3. Resend confirmation email:
```bash
aws sns subscribe \
  --topic-arn <alarm-topic-arn> \
  --protocol email \
  --notification-endpoint your-email@example.com \
  --region us-east-1
```

4. Test SNS topic directly:
```bash
aws sns publish \
  --topic-arn <alarm-topic-arn> \
  --message "Test notification" \
  --subject "CloudWatch Alarm Test" \
  --region us-east-1
```

---

## JWT Token Issues

### Issue: Token Signature Verification Fails

**Symptoms**:
```
jwt.exceptions.InvalidSignatureError: Signature verification failed
```

**Solution**:
1. Verify public key matches private key:
```bash
# Extract public key from private key
openssl rsa -in keys/jwt_private_key.pem -pubout -out keys/jwt_public_key_verify.pem

# Compare with existing public key
diff keys/jwt_public_key.pem keys/jwt_public_key_verify.pem
```

2. Regenerate keys if mismatch:
```bash
openssl genrsa -out keys/jwt_private_key.pem 2048
openssl rsa -in keys/jwt_private_key.pem -pubout -out keys/jwt_public_key.pem
```

3. Update JWT authorizer Lambda with new public key.

### Issue: Token Claims Missing

**Symptoms**:
```
KeyError: 'user_id'
```

**Solution**:
1. Decode token to inspect claims:
```bash
python scripts/generate_jwt.py --decode $JWT_TOKEN
```

2. Verify token generation includes required claims:
```python
payload = {
    'user_id': user_id,  # Required
    'email': email,      # Required
    'iat': issued_at,    # Required
    'exp': expiration    # Required
}
```

3. Regenerate token with correct claims:
```bash
JWT_TOKEN=$(python scripts/generate_jwt.py \
  --user-id user_001 \
  --email user001@example.com)
```

---

## Performance Issues

### Issue: High Latency (>2 seconds per request)

**Symptoms**:
API requests take longer than 2 seconds to complete.

**Solution**:
1. Identify bottleneck using CloudWatch Logs Insights:
```sql
fields @timestamp, @message
| filter @message like /elapsed_ms/
| parse @message /elapsed_ms: (?<latency>\d+)/
| stats avg(latency), max(latency), min(latency) by bin(5m)
```

2. Common causes and solutions:

**Credential Retrieval Latency**:
- Implement caching (5-minute TTL)
- Use Lambda environment variables for static config

**Database Query Latency**:
- Add indexes on frequently queried columns
- Implement query result caching
- Use DynamoDB DAX for caching

**Lambda Cold Start**:
- Increase Lambda memory (faster CPU)
- Use provisioned concurrency
- Implement Lambda warming

3. Monitor component latency:
```bash
# API Gateway latency
aws cloudwatch get-metric-statistics \
  --namespace AWS/ApiGateway \
  --metric-name Latency \
  --dimensions Name=ApiName,Value=demo-ai-agent-security-api \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 300 \
  --statistics Average,Maximum \
  --region us-east-1

# Lambda duration
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Duration \
  --dimensions Name=FunctionName,Value=demo-credential-fetcher \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 300 \
  --statistics Average,Maximum \
  --region us-east-1
```

---

## Debugging Tools

### CloudWatch Logs Insights Queries

**Query 1: Find Failed Requests**
```sql
fields @timestamp, @message
| filter @message like /ERROR/
| sort @timestamp desc
| limit 20
```

**Query 2: Analyze Query Performance**
```sql
fields @timestamp, user_id, query_duration_ms, records_returned
| filter @message like /query_duration_ms/
| stats avg(query_duration_ms), max(query_duration_ms), count() by user_id
```

**Query 3: Track Credential Fetch Latency**
```sql
fields @timestamp, user_id, elapsed_ms
| filter @message like /credential_fetch/
| stats avg(elapsed_ms), max(elapsed_ms), count() by user_id
```

**Query 4: Identify Unauthorized Access Attempts**
```sql
fields @timestamp, user_id, query, records_returned
| filter records_returned = 0 and @message like /unauthorized/
| sort @timestamp desc
```

### AWS X-Ray Tracing

Enable X-Ray for distributed tracing:

```bash
# Enable X-Ray tracing on Lambda
aws lambda update-function-configuration \
  --function-name demo-credential-fetcher \
  --tracing-config Mode=Active \
  --region us-east-1

# View traces
aws xray get-trace-summaries \
  --start-time $(date -u -d '1 hour ago' +%s) \
  --end-time $(date -u +%s) \
  --region us-east-1
```

### Lambda Test Events

Create test events for local debugging:

```json
{
  "requestContext": {
    "authorizer": {
      "user_id": "user_001",
      "email": "user001@example.com"
    }
  },
  "body": "{\"query\":\"Show my records\",\"database\":\"dynamodb\"}"
}
```

Invoke Lambda with test event:
```bash
aws lambda invoke \
  --function-name demo-credential-fetcher \
  --payload file://test-event.json \
  --region us-east-1 \
  response.json

cat response.json | jq
```

## Getting Help

If you encounter issues not covered in this guide:

1. Check CloudWatch Logs for detailed error messages
2. Review CloudFormation stack events for deployment issues
3. Open an issue in the GitHub repository with:
   - Error message and stack trace
   - CloudFormation stack events
   - Lambda function logs
   - Steps to reproduce

## Additional Resources

- [AWS CloudFormation Documentation](https://docs.aws.amazon.com/cloudformation/)
- [AWS Lambda Troubleshooting](https://docs.aws.amazon.com/lambda/latest/dg/lambda-troubleshooting.html)
- [Amazon RDS Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html)
- [DynamoDB Troubleshooting](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Programming.Errors.html)
