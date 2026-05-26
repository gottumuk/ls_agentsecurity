# Troubleshooting Guide for Live Demo

**Purpose**: Quick reference for recovering from technical issues during the 60-minute livestream demonstration.

**Format**: Problem → Diagnosis → Solution → Backup Plan

---

## Quick Reference: Common Issues

| Issue | Quick Fix | Backup Plan |
|-------|-----------|-------------|
| WebSocket connection fails | Refresh page, check JWT token | Use curl commands |
| Bedrock API error | Check rate limits, retry | Use pre-recorded demo |
| Database timeout | Check security groups | Show pre-recorded SQL |
| CloudWatch dashboard slow | Refresh, reduce time range | Show screenshots |
| Web UI unresponsive | Clear cache, restart browser | Use terminal demos |

---

## 1. WebSocket Connection Failure

### Symptoms
- Web UI shows "Connecting..." indefinitely
- Chat messages not sending
- No response from AI agent
- Browser console shows WebSocket errors

### Diagnosis Steps

**Step 1: Check JWT Token**
```bash
# Decode JWT token to check expiration
echo $JWT_TOKEN | cut -d'.' -f2 | base64 -d | jq
```

Look for:
- `exp` field (expiration timestamp)
- Current time > expiration = token expired

**Step 2: Check API Gateway**
```bash
# Test WebSocket endpoint
wscat -c "wss://your-api-id.execute-api.us-east-1.amazonaws.com/prod?token=$JWT_TOKEN"
```

Expected: Connection established
Error: "401 Unauthorized" = JWT validation failed

**Step 3: Check CloudWatch Logs**
```bash
# View API Gateway logs
aws logs tail /aws/apigateway/your-api-id --follow
```

Look for:
- JWT validation errors
- Lambda authorizer failures
- Connection timeout errors

### Solutions

**Solution 1: Regenerate JWT Token**
```bash
# Sign in again to get fresh token
python scripts/generate_jwt_token.py --user persona_a
export JWT_TOKEN="<new-token>"
```

**Solution 2: Restart WebSocket Connection**
1. Close browser tab
2. Clear browser cache (Ctrl+Shift+Delete)
3. Open new tab
4. Navigate to web UI
5. Sign in with fresh credentials

**Solution 3: Check API Gateway Configuration**
```bash
# Verify API Gateway deployment
aws apigatewayv2 get-apis --query 'Items[?Name==`production-demo-websocket`]'
```

Verify:
- API exists
- Stage is deployed
- Routes are configured

### Backup Plan

**Option 1: Use REST API Fallback**
```bash
# Send query via REST API instead of WebSocket
curl -X POST "$REST_API_ENDPOINT/query" \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "Show me my recent orders", "implementation": "both"}'
```

**Option 2: Use curl Commands**
- Show terminal instead of web UI
- Execute queries via curl
- Display JSON responses
- Narrate what the UI would show

**Option 3: Show Pre-Recorded Demo**
- Switch to pre-recorded video of working WebSocket
- Continue narration over video
- Return to live demo when fixed

---

## 2. Bedrock API Error

### Symptoms
- AI agent returns error message
- Query takes too long (>30 seconds)
- "ThrottlingException" or "ModelNotAvailableException"
- Empty or malformed responses

### Diagnosis Steps

**Step 1: Check Bedrock Service Status**
```bash
# Check AWS Service Health Dashboard
# https://health.aws.amazon.com/health/status

# Or check via CLI
aws health describe-events --filter eventTypeCategories=issue
```

**Step 2: Check Rate Limits**
```bash
# View CloudWatch metrics for Bedrock
aws cloudwatch get-metric-statistics \
  --namespace AWS/Bedrock \
  --metric-name Invocations \
  --dimensions Name=ModelId,Value=anthropic.claude-3-5-sonnet-20241022-v2:0 \
  --start-time $(date -u -d '5 minutes ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 60 \
  --statistics Sum
```

**Step 3: Check Lambda Logs**
```bash
# View Lambda function logs
aws logs tail /aws/lambda/production-demo-agent-handler --follow
```

Look for:
- "ThrottlingException"
- "ModelNotAvailableException"
- "ValidationException"
- Timeout errors

### Solutions

**Solution 1: Retry with Exponential Backoff**
```python
# Lambda function should implement retry logic
import time
import boto3
from botocore.exceptions import ClientError

def invoke_bedrock_with_retry(prompt, max_retries=3):
    bedrock = boto3.client('bedrock-runtime')
    
    for attempt in range(max_retries):
        try:
            response = bedrock.invoke_model(...)
            return response
        except ClientError as e:
            if e.response['Error']['Code'] == 'ThrottlingException':
                wait_time = 2 ** attempt  # Exponential backoff
                time.sleep(wait_time)
            else:
                raise
    
    raise Exception("Max retries exceeded")
```

**Solution 2: Switch to Backup Model**
```python
# Use different Claude model if primary is unavailable
BACKUP_MODEL_ID = 'anthropic.claude-3-sonnet-20240229-v1:0'

try:
    response = bedrock.invoke_model(modelId=PRIMARY_MODEL_ID, ...)
except ClientError:
    response = bedrock.invoke_model(modelId=BACKUP_MODEL_ID, ...)
```

**Solution 3: Increase Lambda Timeout**
```bash
# Increase timeout to 60 seconds
aws lambda update-function-configuration \
  --function-name production-demo-agent-handler \
  --timeout 60
```

### Backup Plan

**Option 1: Use Simpler Query Parser**
- Skip Bedrock invocation
- Use regex-based query parser
- Execute database queries directly
- Show that security still works without AI

**Option 2: Show Pre-Recorded Bedrock Responses**
- Load pre-recorded Bedrock responses from file
- Display as if live
- Continue with database queries
- Explain that Bedrock would normally process this

**Option 3: Focus on Database Security**
- Skip AI agent demonstration
- Focus on IAM and RLS enforcement
- Show database queries directly
- Emphasize that security is in infrastructure, not AI

---


## 3. Database Connection Timeout

### Symptoms
- Queries hang indefinitely
- "Connection timeout" errors
- Database queries fail after 30 seconds
- No results returned from DynamoDB or Aurora

### Diagnosis Steps

**Step 1: Check Security Groups**
```bash
# List security groups for Lambda
aws lambda get-function-configuration \
  --function-name production-demo-agent-handler \
  --query 'VpcConfig.SecurityGroupIds'

# Check security group rules
aws ec2 describe-security-groups \
  --group-ids sg-xxxxx \
  --query 'SecurityGroups[0].IpPermissions'
```

Verify:
- Lambda security group allows outbound to Aurora (port 5432)
- Aurora security group allows inbound from Lambda

**Step 2: Check VPC Configuration**
```bash
# Verify Lambda is in correct subnets
aws lambda get-function-configuration \
  --function-name production-demo-agent-handler \
  --query 'VpcConfig.SubnetIds'

# Check route tables
aws ec2 describe-route-tables \
  --filters "Name=association.subnet-id,Values=subnet-xxxxx"
```

Verify:
- Lambda in private subnets
- Route table has route to NAT gateway (for internet access)
- Route table has local route for VPC CIDR

**Step 3: Check Database Status**
```bash
# Check Aurora cluster status
aws rds describe-db-clusters \
  --db-cluster-identifier production-demo-cluster \
  --query 'DBClusters[0].Status'

# Check DynamoDB table status
aws dynamodb describe-table \
  --table-name production-demo-user-records \
  --query 'Table.TableStatus'
```

Expected: "available" for both

### Solutions

**Solution 1: Update Security Group Rules**
```bash
# Add inbound rule to Aurora security group
aws ec2 authorize-security-group-ingress \
  --group-id sg-aurora-xxxxx \
  --protocol tcp \
  --port 5432 \
  --source-group sg-lambda-xxxxx
```

**Solution 2: Test Database Connection from Lambda**
```python
# Add test function to Lambda
import psycopg2
import boto3

def test_aurora_connection():
    try:
        conn = psycopg2.connect(
            host=os.environ['AURORA_ENDPOINT'],
            database=os.environ['AURORA_DATABASE'],
            user='app_user',
            password=get_password(),
            connect_timeout=5
        )
        conn.close()
        return "Connection successful"
    except Exception as e:
        return f"Connection failed: {str(e)}"
```

**Solution 3: Increase Connection Timeout**
```python
# Increase timeout in database connection
conn = psycopg2.connect(
    ...,
    connect_timeout=30  # Increase from 5 to 30 seconds
)
```

### Backup Plan

**Option 1: Use Pre-Seeded Data**
- Load data from local JSON file instead of database
- Simulate database responses
- Continue demonstration with mock data
- Explain that real database would return same results

**Option 2: Show Pre-Recorded SQL Session**
- Switch to pre-recorded video of SQL queries
- Show expected results
- Continue narration
- Return to live demo when fixed

**Option 3: Skip Database Queries**
- Focus on architecture explanation
- Show IAM policies and RLS policies
- Explain how they would enforce security
- Use slides instead of live queries

---

## 4. CloudWatch Dashboard Loading Issues

### Symptoms
- Dashboard takes >30 seconds to load
- Widgets show "Loading..." indefinitely
- Metrics not displaying
- "No data available" errors

### Diagnosis Steps

**Step 1: Check Time Range**
- Dashboard time range too large (e.g., 7 days)
- Too many data points to render
- Browser memory exhausted

**Step 2: Check Metric Availability**
```bash
# List available metrics
aws cloudwatch list-metrics \
  --namespace ProductionAIAgentDemo

# Get metric statistics
aws cloudwatch get-metric-statistics \
  --namespace ProductionAIAgentDemo \
  --metric-name QueryCount \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 60 \
  --statistics Sum
```

**Step 3: Check Browser Console**
- Open browser DevTools (F12)
- Check Console for errors
- Check Network tab for failed requests

### Solutions

**Solution 1: Reduce Time Range**
- Change dashboard time range to "Last 1 hour"
- Refresh dashboard
- Widgets should load faster

**Solution 2: Simplify Dashboard**
- Remove complex widgets temporarily
- Keep only essential metrics
- Add widgets back one at a time

**Solution 3: Use CloudWatch Insights**
```bash
# Query logs directly instead of dashboard
aws logs start-query \
  --log-group-name /aws/lambda/production-demo-agent-handler \
  --start-time $(date -u -d '1 hour ago' +%s) \
  --end-time $(date -u +%s) \
  --query-string 'fields @timestamp, user_id, records_returned | filter unauthorized_access = true'
```

### Backup Plan

**Option 1: Show Pre-Captured Screenshots**
- Display screenshots of dashboard from previous run
- Explain what each widget shows
- Use screenshots to illustrate points

**Option 2: Use CLI to Query Metrics**
```bash
# Show metrics via CLI instead of dashboard
aws cloudwatch get-metric-statistics \
  --namespace ProductionAIAgentDemo \
  --metric-name QueryCount \
  --dimensions Name=UserId,Value=persona_a \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 300 \
  --statistics Sum \
  --output table
```

**Option 3: Skip Dashboard Demo**
- Focus on CloudWatch Logs instead
- Show log entries directly
- Explain what dashboard would show
- Continue with rest of demonstration

---

## 5. Web UI Unresponsive

### Symptoms
- Page not loading
- Buttons not responding to clicks
- JavaScript errors in console
- White screen or blank page

### Diagnosis Steps

**Step 1: Check Browser Console**
- Open DevTools (F12)
- Check Console tab for errors
- Look for JavaScript exceptions
- Check Network tab for failed requests

**Step 2: Check Web UI Deployment**
```bash
# Verify S3 bucket has files
aws s3 ls s3://production-demo-web-ui/ --recursive

# Check CloudFront distribution status
aws cloudfront get-distribution \
  --id E1234567890ABC \
  --query 'Distribution.Status'
```

**Step 3: Test API Endpoints**
```bash
# Test REST API
curl -X GET "$API_ENDPOINT/health" \
  -H "Authorization: Bearer $JWT_TOKEN"

# Test WebSocket
wscat -c "wss://your-api-id.execute-api.us-east-1.amazonaws.com/prod?token=$JWT_TOKEN"
```

### Solutions

**Solution 1: Hard Refresh**
- Press Ctrl+Shift+R (Windows/Linux) or Cmd+Shift+R (Mac)
- Clears browser cache
- Reloads all resources

**Solution 2: Clear Browser Cache**
1. Open DevTools (F12)
2. Right-click Refresh button
3. Select "Empty Cache and Hard Reload"
4. Wait for page to reload

**Solution 3: Try Different Browser**
- Open in Chrome if using Firefox
- Open in Firefox if using Chrome
- Use incognito/private mode

### Backup Plan

**Option 1: Use Terminal Demos**
- Switch to terminal-based demonstrations
- Use curl commands for queries
- Show JSON responses
- Narrate what UI would display

**Option 2: Show Pre-Recorded UI Demo**
- Switch to pre-recorded video of working UI
- Continue narration over video
- Show key interactions
- Return to live demo when fixed

**Option 3: Use Backup Laptop**
- Switch to backup laptop with working UI
- Continue demonstration
- Troubleshoot primary laptop offline

---

## 6. Alarm Not Triggering

### Symptoms
- Simulation script completes but alarm stays in OK state
- Expected alarm notification not received
- Alarm state not changing in CloudWatch console

### Diagnosis Steps

**Step 1: Check Alarm Configuration**
```bash
# Describe alarm
aws cloudwatch describe-alarms \
  --alarm-names QueryVolumeAlarm \
  --query 'MetricAlarms[0].[Threshold,EvaluationPeriods,ComparisonOperator]'
```

Verify:
- Threshold is correct (e.g., 100)
- Evaluation periods is correct (e.g., 2)
- Comparison operator is correct (e.g., GreaterThanThreshold)

**Step 2: Check Metric Data**
```bash
# Get recent metric data
aws cloudwatch get-metric-statistics \
  --namespace ProductionAIAgentDemo \
  --metric-name QueryCount \
  --dimensions Name=UserId,Value=persona_a \
  --start-time $(date -u -d '5 minutes ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 60 \
  --statistics Sum
```

Verify:
- Metric data exists
- Values exceed threshold
- Timestamps are recent

**Step 3: Check SNS Subscription**
```bash
# List SNS subscriptions
aws sns list-subscriptions-by-topic \
  --topic-arn arn:aws:sns:us-east-1:ACCOUNT:security-alarms

# Check subscription status
aws sns get-subscription-attributes \
  --subscription-arn arn:aws:sns:...
```

Verify:
- Subscription exists
- Status is "Confirmed"
- Email address is correct

### Solutions

**Solution 1: Wait for Evaluation Period**
- Alarms evaluate every 60 seconds
- Need 2 consecutive periods above threshold
- Wait 2-3 minutes for alarm to trigger

**Solution 2: Manually Publish Metrics**
```bash
# Publish metric data manually
aws cloudwatch put-metric-data \
  --namespace ProductionAIAgentDemo \
  --metric-name QueryCount \
  --dimensions Name=UserId,Value=persona_a \
  --value 150 \
  --timestamp $(date -u +%Y-%m-%dT%H:%M:%S)
```

**Solution 3: Lower Alarm Threshold Temporarily**
```bash
# Update alarm threshold
aws cloudwatch put-metric-alarm \
  --alarm-name QueryVolumeAlarm \
  --threshold 50 \
  --evaluation-periods 1 \
  --comparison-operator GreaterThanThreshold \
  --metric-name QueryCount \
  --namespace ProductionAIAgentDemo \
  --statistic Sum \
  --period 60
```

### Backup Plan

**Option 1: Show Pre-Captured Alarm Notification**
- Display screenshot of alarm email from previous run
- Explain what triggered the alarm
- Show alarm state change in console

**Option 2: Manually Trigger Alarm**
```bash
# Set alarm state manually
aws cloudwatch set-alarm-state \
  --alarm-name QueryVolumeAlarm \
  --state-value ALARM \
  --state-reason "Manual trigger for demonstration"
```

**Option 3: Skip Alarm Demo**
- Explain how alarms work conceptually
- Show alarm configuration
- Describe expected behavior
- Continue with rest of demonstration

---

## 7. General Recovery Procedures

### If Multiple Issues Occur

**Priority Order**:
1. Fix WebSocket connection (critical for demo)
2. Fix database connection (critical for queries)
3. Fix Bedrock API (can use fallback)
4. Fix CloudWatch dashboard (can use screenshots)
5. Fix alarms (can skip if necessary)

**Escalation Path**:
1. Try quick fixes (refresh, retry, regenerate tokens)
2. Switch to backup plans (pre-recorded videos, screenshots)
3. Skip problematic segments
4. Focus on architecture explanation
5. Reschedule demo if critical failures

### Communication with Audience

**If Technical Issue Occurs**:
1. Acknowledge the issue immediately
2. Explain what should be happening
3. Attempt quick fix (30 seconds max)
4. Switch to backup plan if fix fails
5. Continue demonstration

**Example Script**:
> "We're experiencing a WebSocket connection issue. This happens sometimes in live demos. While we troubleshoot, let me show you what the UI would look like using this pre-recorded video. The important thing is the security architecture, which I'll explain as we go."

### Post-Demo Actions

**After Livestream**:
1. Document all issues encountered
2. Identify root causes
3. Implement fixes
4. Test fixes thoroughly
5. Update troubleshooting guide
6. Prepare better backup plans

---

## 8. Pre-Demo Checklist

### 30 Minutes Before Stream

**Infrastructure Health Check**:
- [ ] CloudFormation stack status: CREATE_COMPLETE
- [ ] Lambda functions responding (test invocation)
- [ ] DynamoDB table accessible (test query)
- [ ] Aurora cluster available (test connection)
- [ ] API Gateway endpoints responding
- [ ] CloudWatch dashboard loading
- [ ] SNS subscriptions confirmed

**Credentials and Tokens**:
- [ ] JWT tokens generated for all personas
- [ ] Tokens not expired (check expiration time)
- [ ] Environment variables exported
- [ ] AWS CLI configured with correct profile

**Web UI**:
- [ ] Web UI accessible via CloudFront URL
- [ ] Sign-in working
- [ ] WebSocket connection establishing
- [ ] Queries executing successfully
- [ ] Attack library loading

**Backup Content**:
- [ ] Pre-recorded videos ready
- [ ] Screenshots captured
- [ ] Backup slides loaded
- [ ] Pre-recorded SQL sessions ready

### 5 Minutes Before Stream

**Final Checks**:
- [ ] Test one query end-to-end
- [ ] Verify CloudWatch logs appearing
- [ ] Check alarm states (all OK)
- [ ] Verify screen share working
- [ ] Test audio/video
- [ ] Close unnecessary applications
- [ ] Disable notifications

---

## 9. Emergency Contacts

**AWS Support**:
- Support case: [Create case in AWS Console]
- Phone: [AWS Support phone number]

**Team Contacts**:
- Technical Lead: [Contact info]
- Backup Presenter: [Contact info]
- AWS Solutions Architect: [Contact info]

**Escalation**:
- If critical failure: Contact technical lead immediately
- If AWS service outage: Check AWS Service Health Dashboard
- If unable to recover: Switch to backup presenter or reschedule

---

## 10. Lessons Learned Template

**After Each Demo**:

**What Worked Well**:
- [List successful elements]

**Issues Encountered**:
- [List all technical issues]

**Root Causes**:
- [Identify root causes for each issue]

**Fixes Implemented**:
- [Document fixes applied]

**Improvements for Next Time**:
- [List improvements to prevent future issues]

**Updated Backup Plans**:
- [Document new backup plans created]

---

**End of Troubleshooting Guide**

