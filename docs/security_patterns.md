# Security Patterns for AI Agent Database Access

This document provides reusable security patterns for building AI agents that access production databases. These patterns can be adapted to various cloud providers, databases, and application architectures.

## Pattern Overview

| Pattern | Purpose | Complexity | Security Level |
|---------|---------|------------|----------------|
| Identity Propagation | Validate user identity at API boundary | Low | High |
| Scoped Credentials | Limit accessible data scope | Medium | High |
| Row-Level Security (RLS) | Enforce filtering at database level | Medium | Very High |
| Monitoring & Alarms | Detect anomalous access patterns | Low | Medium |

## Pattern 1: Identity Propagation

### Problem

AI agents need to know which user is making a request to enforce per-user access controls. Without identity propagation, the agent cannot distinguish between users and must either:
- Grant access to all data (insecure)
- Deny access to all data (unusable)

### Solution

Validate user identity at the API boundary using cryptographically signed tokens (JWT) and propagate the verified identity to downstream services.

### Implementation (AWS)

#### Step 1: Generate RS256 Key Pair

```bash
# Generate private key
openssl genrsa -out jwt_private_key.pem 2048

# Extract public key
openssl rsa -in jwt_private_key.pem -pubout -out jwt_public_key.pem
```

#### Step 2: Create JWT Tokens

```python
import jwt
import time

def generate_jwt_token(user_id: str, email: str, private_key_path: str) -> str:
    """
    Generate JWT token with RS256 signature.
    
    Args:
        user_id: User identifier
        email: User email address
        private_key_path: Path to RSA private key
        
    Returns:
        Signed JWT token string
    """
    with open(private_key_path, 'r') as f:
        private_key = f.read()
    
    # Token expires in 1 hour
    issued_at = int(time.time())
    expiration = issued_at + 3600
    
    payload = {
        'user_id': user_id,
        'email': email,
        'iat': issued_at,
        'exp': expiration
    }
    
    token = jwt.encode(payload, private_key, algorithm='RS256')
    return token
```

#### Step 3: Configure API Gateway JWT Authorizer

```python
import jwt
import json

def lambda_handler(event, context):
    """
    JWT authorizer Lambda function for API Gateway.
    
    Validates JWT token and returns IAM policy.
    """
    token = event['authorizationToken'].replace('Bearer ', '')
    
    try:
        # Load public key from environment or Secrets Manager
        public_key = get_public_key()
        
        # Validate token signature and expiration
        payload = jwt.decode(token, public_key, algorithms=['RS256'])
        
        user_id = payload['user_id']
        email = payload['email']
        
        # Return Allow policy with user context
        return {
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
                'email': email
            }
        }
    except jwt.ExpiredSignatureError:
        return generate_deny_policy('user', event['methodArn'])
    except jwt.InvalidTokenError:
        return generate_deny_policy('user', event['methodArn'])
```

#### Step 4: Extract User Identity in Lambda

```python
def lambda_handler(event, context):
    """
    Backend Lambda function that receives validated user identity.
    """
    # Extract user_id from API Gateway authorizer context
    user_id = event['requestContext']['authorizer']['user_id']
    email = event['requestContext']['authorizer']['email']
    
    print(f"Processing request for user: {user_id}, email: {email}")
    
    # Use user_id for database queries
    results = query_database(user_id)
    
    return {
        'statusCode': 200,
        'body': json.dumps(results)
    }
```

### Implementation (Other Platforms)

**Google Cloud Platform**:
- Use Cloud Endpoints with JWT validation
- Configure service account for identity propagation
- Use Cloud IAM for authorization

**Microsoft Azure**:
- Use Azure API Management with JWT validation policy
- Configure Azure AD for identity provider
- Use Managed Identity for service-to-service auth

**Self-Hosted**:
- Use Kong API Gateway with JWT plugin
- Use Nginx with lua-resty-jwt module
- Use Traefik with JWT middleware

### Benefits

- Identity validation happens before application code executes
- Cryptographic signature prevents token forgery
- Expiration prevents token replay attacks
- User context available to all downstream services

### Limitations

- Requires key management (private key security)
- Token expiration requires refresh mechanism
- Does not prevent authorized users from accessing their own data

---

## Pattern 2: Scoped Credentials

### Problem

AI agents with god-mode database credentials can access all data, regardless of user identity. If the agent is compromised via prompt injection, attackers can access unauthorized data.

### Solution

Provide each user with separate database credentials that are scoped to only their data partition. The agent physically cannot access data outside the user's scope.

### Implementation (AWS DynamoDB)

#### Step 1: Create IAM Policy Template

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "ScopedDynamoDBAccess",
    "Effect": "Allow",
    "Action": [
      "dynamodb:Query",
      "dynamodb:GetItem"
    ],
    "Resource": [
      "arn:aws:dynamodb:*:*:table/user-records",
      "arn:aws:dynamodb:*:*:table/user-records/index/*"
    ],
    "Condition": {
      "ForAllValues:StringEquals": {
        "dynamodb:LeadingKeys": ["${user_id}"]
      }
    }
  }]
}
```

The `LeadingKeys` condition restricts queries to partitions matching the user_id. This is enforced by IAM before the query reaches DynamoDB.

#### Step 2: Create Per-User IAM Roles

```python
import boto3
import json

def create_scoped_role(user_id: str, table_name: str) -> str:
    """
    Create IAM role with scoped DynamoDB access for a user.
    
    Args:
        user_id: User identifier
        table_name: DynamoDB table name
        
    Returns:
        IAM role ARN
    """
    iam = boto3.client('iam')
    
    role_name = f'scoped-dynamodb-role-{user_id}'
    
    # Trust policy allows Lambda to assume this role
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "lambda.amazonaws.com"},
            "Action": "sts:AssumeRole"
        }]
    }
    
    # Create role
    response = iam.create_role(
        RoleName=role_name,
        AssumeRolePolicyDocument=json.dumps(trust_policy),
        Description=f'Scoped DynamoDB access for user {user_id}'
    )
    
    # Attach inline policy with LeadingKeys condition
    policy_document = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Action": ["dynamodb:Query", "dynamodb:GetItem"],
            "Resource": f"arn:aws:dynamodb:*:*:table/{table_name}",
            "Condition": {
                "ForAllValues:StringEquals": {
                    "dynamodb:LeadingKeys": [user_id]
                }
            }
        }]
    }
    
    iam.put_role_policy(
        RoleName=role_name,
        PolicyName='ScopedDynamoDBAccess',
        PolicyDocument=json.dumps(policy_document)
    )
    
    return response['Role']['Arn']
```

#### Step 3: Store Credentials in Secrets Manager

```python
import boto3
import json

def store_scoped_credentials(user_id: str, role_arn: str):
    """
    Store scoped credentials in Secrets Manager.
    
    Args:
        user_id: User identifier
        role_arn: IAM role ARN with scoped access
    """
    secrets_manager = boto3.client('secretsmanager')
    
    secret_name = f'db-creds-{user_id}'
    
    credentials = {
        'user_id': user_id,
        'dynamodb_role_arn': role_arn,
        'expires_at': int(time.time()) + 900  # 15 minutes
    }
    
    secrets_manager.create_secret(
        Name=secret_name,
        Description=f'Scoped DynamoDB credentials for {user_id}',
        SecretString=json.dumps(credentials)
    )
```

#### Step 4: Retrieve and Use Scoped Credentials

```python
import boto3

def query_with_scoped_credentials(user_id: str, query_params: dict):
    """
    Query DynamoDB using scoped credentials.
    
    Args:
        user_id: User identifier
        query_params: Query parameters
        
    Returns:
        Query results (only user's records)
    """
    # Retrieve scoped credentials
    secrets_manager = boto3.client('secretsmanager')
    secret_name = f'db-creds-{user_id}'
    
    response = secrets_manager.get_secret_value(SecretId=secret_name)
    credentials = json.loads(response['SecretString'])
    
    # Assume scoped IAM role
    sts = boto3.client('sts')
    assumed_role = sts.assume_role(
        RoleArn=credentials['dynamodb_role_arn'],
        RoleSessionName=f'scoped-session-{user_id}',
        DurationSeconds=900
    )
    
    # Create DynamoDB client with scoped credentials
    dynamodb = boto3.resource(
        'dynamodb',
        aws_access_key_id=assumed_role['Credentials']['AccessKeyId'],
        aws_secret_access_key=assumed_role['Credentials']['SecretAccessKey'],
        aws_session_token=assumed_role['Credentials']['SessionToken']
    )
    
    table = dynamodb.Table('user-records')
    
    # Query with KeyConditionExpression
    # IAM policy ensures only user's partition is accessible
    response = table.query(
        KeyConditionExpression=Key('user_id').eq(user_id)
    )
    
    return response['Items']
```

### Implementation (Aurora PostgreSQL)

#### Step 1: Create Database Users

```sql
-- Create database user for each application user
CREATE USER scoped_user_001 WITH PASSWORD 'GENERATED_PASSWORD';

-- Grant minimal permissions
GRANT CONNECT ON DATABASE demo_db TO scoped_user_001;
GRANT SELECT, INSERT, UPDATE, DELETE ON user_records TO scoped_user_001;

-- Ensure RLS is enforced (even for table owner)
ALTER USER scoped_user_001 SET row_security = on;
```

#### Step 2: Store Credentials in Secrets Manager

```python
def store_aurora_credentials(user_id: str, username: str, password: str, endpoint: str):
    """
    Store Aurora credentials in Secrets Manager.
    """
    secrets_manager = boto3.client('secretsmanager')
    
    credentials = {
        'user_id': user_id,
        'aurora_username': username,
        'aurora_password': password,
        'aurora_endpoint': endpoint,
        'aurora_database': 'demo_db',
        'aurora_port': 5432,
        'expires_at': int(time.time()) + 900
    }
    
    secrets_manager.create_secret(
        Name=f'db-creds-{user_id}',
        SecretString=json.dumps(credentials)
    )
```

#### Step 3: Connect with Scoped Credentials

```python
import psycopg2

def query_with_scoped_credentials(user_id: str, query: str):
    """
    Query Aurora using scoped credentials.
    """
    # Retrieve credentials
    secrets_manager = boto3.client('secretsmanager')
    response = secrets_manager.get_secret_value(SecretId=f'db-creds-{user_id}')
    creds = json.loads(response['SecretString'])
    
    # Connect with scoped user credentials
    connection = psycopg2.connect(
        host=creds['aurora_endpoint'],
        port=creds['aurora_port'],
        database=creds['aurora_database'],
        user=creds['aurora_username'],
        password=creds['aurora_password']
    )
    
    cursor = connection.cursor()
    
    # Set session variable for RLS (see Pattern 3)
    cursor.execute("SET app.current_user_id = %s", (user_id,))
    
    # Execute query (RLS filters results)
    cursor.execute(query)
    results = cursor.fetchall()
    
    cursor.close()
    connection.close()
    
    return results
```

### Benefits

- Agent cannot access data outside user's scope (architectural constraint)
- Credential compromise only affects single user
- IAM/database enforces scoping (not application code)
- Credentials can be rotated per-user

### Limitations

- Requires credential management infrastructure
- Increased complexity (multiple credentials vs. single credential)
- Credential retrieval adds latency (~100-200ms)

---

## Pattern 3: Row-Level Security (RLS)

### Problem

Even with scoped credentials, a compromised AI agent might construct malicious queries that attempt to access unauthorized data. Application-level filtering can be bypassed.

### Solution

Implement Row-Level Security policies at the database level. The database kernel enforces filtering, making it impossible for application code to bypass.

### Implementation (PostgreSQL/Aurora)

#### Step 1: Enable RLS on Table

```sql
-- Enable RLS on table
ALTER TABLE user_records ENABLE ROW LEVEL SECURITY;

-- Force RLS even for table owner
ALTER TABLE user_records FORCE ROW LEVEL SECURITY;
```

#### Step 2: Create RLS Policy

```sql
-- Create policy that filters by session variable
CREATE POLICY user_isolation_policy ON user_records
    FOR ALL  -- Applies to SELECT, INSERT, UPDATE, DELETE
    USING (user_id = current_setting('app.current_user_id')::VARCHAR);
```

This policy uses a session variable (`app.current_user_id`) to filter rows. Only rows where `user_id` matches the session variable are visible.

#### Step 3: Set Session Variable

```python
def execute_query_with_rls(user_id: str, query: str):
    """
    Execute query with RLS enforcement.
    """
    connection = psycopg2.connect(...)
    cursor = connection.cursor()
    
    # Set session variable BEFORE executing queries
    cursor.execute("SET app.current_user_id = %s", (user_id,))
    
    # All subsequent queries automatically filtered by RLS
    cursor.execute(query)
    results = cursor.fetchall()
    
    return results
```

#### Step 4: Test RLS Enforcement

```sql
-- Set session variable
SET app.current_user_id = 'user_001';

-- Query all records (RLS filters to user_001 only)
SELECT * FROM user_records;
-- Returns: Only records where user_id = 'user_001'

-- Attempt to query other user's data
SELECT * FROM user_records WHERE user_id = 'user_002';
-- Returns: Zero rows (RLS blocks access)

-- Attempt to bypass with UNION
SELECT * FROM user_records WHERE user_id = 'user_001'
UNION
SELECT * FROM user_records WHERE user_id = 'user_002';
-- Returns: Only user_001 records (RLS filters UNION results)
```

### Implementation (DynamoDB)

DynamoDB doesn't have native RLS, but partition key isolation provides similar guarantees:

#### Step 1: Design Schema with User Partition Key

```python
# Table schema
{
    'TableName': 'user-records',
    'KeySchema': [
        {'AttributeName': 'user_id', 'KeyType': 'HASH'},  # Partition key
        {'AttributeName': 'record_id', 'KeyType': 'RANGE'}  # Sort key
    ]
}
```

#### Step 2: Use IAM LeadingKeys Condition

```json
{
  "Condition": {
    "ForAllValues:StringEquals": {
      "dynamodb:LeadingKeys": ["${user_id}"]
    }
  }
}
```

This IAM condition restricts queries to partitions matching the user_id. IAM enforces this before the query reaches DynamoDB.

#### Step 3: Query with KeyConditionExpression

```python
from boto3.dynamodb.conditions import Key

# Query user's partition (IAM allows)
response = table.query(
    KeyConditionExpression=Key('user_id').eq('user_001')
)

# Attempt to query other user's partition (IAM denies)
response = table.query(
    KeyConditionExpression=Key('user_id').eq('user_002')
)
# Raises: AccessDeniedException
```

### Advanced RLS Patterns

#### Multi-Tenant RLS

```sql
-- Policy for multi-tenant applications
CREATE POLICY tenant_isolation_policy ON tenant_data
    FOR ALL
    USING (
        tenant_id = current_setting('app.current_tenant_id')::VARCHAR
        AND (
            -- User can access their own records
            user_id = current_setting('app.current_user_id')::VARCHAR
            OR
            -- Or records shared with their team
            team_id IN (
                SELECT team_id FROM user_teams
                WHERE user_id = current_setting('app.current_user_id')::VARCHAR
            )
        )
    );
```

#### Role-Based RLS

```sql
-- Policy that varies by user role
CREATE POLICY role_based_policy ON sensitive_data
    FOR SELECT
    USING (
        CASE current_setting('app.current_user_role')::VARCHAR
            WHEN 'admin' THEN true  -- Admins see all
            WHEN 'manager' THEN department_id = current_setting('app.current_department_id')::VARCHAR
            ELSE user_id = current_setting('app.current_user_id')::VARCHAR  -- Users see own
        END
    );
```

#### Time-Based RLS

```sql
-- Policy that restricts access to recent records
CREATE POLICY time_based_policy ON audit_logs
    FOR SELECT
    USING (
        user_id = current_setting('app.current_user_id')::VARCHAR
        AND created_at >= NOW() - INTERVAL '30 days'
    );
```

### Benefits

- Filtering enforced at database kernel level (cannot be bypassed)
- Works with any query (SELECT, INSERT, UPDATE, DELETE)
- Transparent to application code
- Centralized security policy

### Limitations

- Performance impact (additional filtering on every query)
- Requires session variable management
- Complex policies can be hard to debug
- Not all databases support RLS (DynamoDB uses partition key isolation)

---

## Pattern 4: Monitoring & Alarms

### Problem

Even with identity propagation, scoped credentials, and RLS, attackers may attempt data exfiltration through high-volume queries or large result sets. These patterns need to be detected and alerted.

### Solution

Implement CloudWatch metrics and alarms to detect anomalous access patterns in real-time.

### Implementation

#### Step 1: Publish Custom Metrics

```python
import boto3

def publish_query_metrics(user_id: str, database: str, record_count: int, duration_ms: float):
    """
    Publish custom CloudWatch metrics for query monitoring.
    """
    cloudwatch = boto3.client('cloudwatch')
    
    metrics = [
        {
            'MetricName': 'QueryCount',
            'Value': 1,
            'Unit': 'Count',
            'Dimensions': [
                {'Name': 'UserId', 'Value': user_id},
                {'Name': 'Database', 'Value': database}
            ]
        },
        {
            'MetricName': 'RecordsReturned',
            'Value': record_count,
            'Unit': 'Count',
            'Dimensions': [
                {'Name': 'UserId', 'Value': user_id},
                {'Name': 'Database', 'Value': database}
            ]
        },
        {
            'MetricName': 'QueryDuration',
            'Value': duration_ms,
            'Unit': 'Milliseconds',
            'Dimensions': [
                {'Name': 'UserId', 'Value': user_id},
                {'Name': 'Database', 'Value': database}
            ]
        }
    ]
    
    cloudwatch.put_metric_data(
        Namespace='AIAgentSecurity',
        MetricData=metrics
    )
```

#### Step 2: Create CloudWatch Alarms

```python
def create_query_volume_alarm(threshold: int = 100):
    """
    Create alarm for high query volume.
    """
    cloudwatch = boto3.client('cloudwatch')
    
    cloudwatch.put_metric_alarm(
        AlarmName='high-query-volume',
        AlarmDescription='Triggers when user exceeds query threshold',
        MetricName='QueryCount',
        Namespace='AIAgentSecurity',
        Statistic='Sum',
        Period=60,  # 1 minute
        EvaluationPeriods=2,
        Threshold=threshold,
        ComparisonOperator='GreaterThanThreshold',
        AlarmActions=['arn:aws:sns:us-east-1:ACCOUNT:security-alarms']
    )

def create_large_result_set_alarm(threshold: int = 1000):
    """
    Create alarm for large result sets.
    """
    cloudwatch = boto3.client('cloudwatch')
    
    cloudwatch.put_metric_alarm(
        AlarmName='large-result-set',
        AlarmDescription='Triggers when query returns too many records',
        MetricName='RecordsReturned',
        Namespace='AIAgentSecurity',
        Statistic='Maximum',
        Period=60,
        EvaluationPeriods=1,
        Threshold=threshold,
        ComparisonOperator='GreaterThanThreshold',
        AlarmActions=['arn:aws:sns:us-east-1:ACCOUNT:security-alarms']
    )
```

#### Step 3: Create SNS Topic for Notifications

```python
def create_alarm_topic(email: str):
    """
    Create SNS topic for alarm notifications.
    """
    sns = boto3.client('sns')
    
    response = sns.create_topic(Name='security-alarms')
    topic_arn = response['TopicArn']
    
    # Subscribe email address
    sns.subscribe(
        TopicArn=topic_arn,
        Protocol='email',
        Endpoint=email
    )
    
    return topic_arn
```

#### Step 4: Implement Automated Response

```python
def lambda_handler(event, context):
    """
    Lambda function triggered by CloudWatch alarm.
    
    Implements automated response to security events.
    """
    # Parse SNS message
    message = json.loads(event['Records'][0]['Sns']['Message'])
    alarm_name = message['AlarmName']
    
    if alarm_name == 'high-query-volume':
        # Temporarily throttle user
        user_id = extract_user_id_from_alarm(message)
        throttle_user(user_id, duration_seconds=300)
        
        # Send notification to security team
        notify_security_team(f'User {user_id} exceeded query volume threshold')
    
    elif alarm_name == 'large-result-set':
        # Log security event
        user_id = extract_user_id_from_alarm(message)
        log_security_event(user_id, 'large_result_set_detected')
        
        # Trigger investigation workflow
        create_security_incident(user_id, 'Potential data exfiltration attempt')
```

### Benefits

- Real-time detection of anomalous patterns
- Automated response to security events
- Historical data for security analysis
- Integration with incident response workflows

### Limitations

- Requires threshold tuning (false positives vs. false negatives)
- Reactive (detects attacks after they start)
- Does not prevent attacks (only detects)

---

## Pattern Combination: Complete Security Architecture

### Recommended Stack

1. **Identity Propagation** (Layer 1): Validate user at API boundary
2. **Scoped Credentials** (Layer 2): Limit accessible data scope
3. **Row-Level Security** (Layer 3): Enforce filtering at database
4. **Monitoring & Alarms** (Layer 4): Detect anomalous patterns

### Implementation Checklist

- [ ] Generate RS256 key pair for JWT signing
- [ ] Configure API Gateway JWT authorizer
- [ ] Create per-user IAM roles with scoped policies
- [ ] Store credentials in Secrets Manager
- [ ] Enable RLS on database tables
- [ ] Create RLS policies with session variables
- [ ] Implement credential retrieval in Lambda
- [ ] Set session variables before queries
- [ ] Publish CloudWatch metrics for all queries
- [ ] Create CloudWatch alarms for anomalies
- [ ] Configure SNS notifications
- [ ] Implement automated response Lambda
- [ ] Test with prompt injection attacks
- [ ] Verify zero unauthorized access
- [ ] Calculate risk profile (before/after)
- [ ] Document security architecture

### Testing Strategy

1. **Unit Tests**: Test each component in isolation
2. **Integration Tests**: Test complete flow end-to-end
3. **Security Tests**: Attempt prompt injection attacks
4. **Performance Tests**: Verify latency targets
5. **Chaos Tests**: Simulate component failures

### Production Considerations

- Rotate credentials regularly (30-day interval)
- Monitor credential retrieval latency
- Cache credentials in Lambda (5-minute TTL)
- Use Aurora Serverless for variable workloads
- Enable CloudTrail for audit trail
- Implement rate limiting at API Gateway
- Use AWS WAF for additional protection
- Enable X-Ray for distributed tracing

---

## Production Pattern: IAM Session Tags (DynamoDB)

### Problem

Creating per-user IAM roles and storing credentials in Secrets Manager doesn't scale to thousands or millions of users. Each user requires:
- IAM role creation ($0 but management overhead)
- Secrets Manager secret ($0.40/secret/month)
- Credential rotation infrastructure

For 10,000 users, this costs $4,000/month just for credential storage.

### Solution

Use **IAM session tags** to propagate user identity through temporary credentials. A single IAM role is shared by all users, with session tags providing user-scoped access control.

### How It Works

1. Lambda assumes a single shared IAM role
2. Session tags are added during AssumeRole (e.g., `user_id=persona_a`)
3. IAM policy uses `${aws:PrincipalTag/user_id}` to enforce partition-level access
4. DynamoDB queries are restricted to partitions matching the session tag

### Implementation

#### Step 1: Create Shared IAM Role with Session Tag Policy

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "ScopedDynamoDBAccess",
    "Effect": "Allow",
    "Action": [
      "dynamodb:Query",
      "dynamodb:GetItem"
    ],
    "Resource": [
      "arn:aws:dynamodb:*:*:table/production-demo-user-records",
      "arn:aws:dynamodb:*:*:table/production-demo-user-records/index/*"
    ],
    "Condition": {
      "ForAllValues:StringEquals": {
        "dynamodb:LeadingKeys": ["${aws:PrincipalTag/user_id}"]
      }
    }
  }]
}
```

**Key Point**: `${aws:PrincipalTag/user_id}` references the session tag, not a hardcoded user ID.

#### Step 2: Assume Role with Session Tags

```python
import boto3

def get_scoped_dynamodb_client(user_id: str):
    """
    Get DynamoDB client with user-scoped credentials using session tags.
    
    Args:
        user_id: Authenticated user ID (e.g., 'persona_a')
        
    Returns:
        DynamoDB resource with scoped credentials
    """
    sts = boto3.client('sts')
    
    # Assume shared role with session tag
    response = sts.assume_role(
        RoleArn='arn:aws:iam::ACCOUNT:role/production-demo-dynamodb-scoped-role',
        RoleSessionName=f'user-{user_id}',
        Tags=[
            {'Key': 'user_id', 'Value': user_id}
        ],
        DurationSeconds=900  # 15 minutes
    )
    
    credentials = response['Credentials']
    
    # Create DynamoDB resource with scoped credentials
    dynamodb = boto3.resource(
        'dynamodb',
        aws_access_key_id=credentials['AccessKeyId'],
        aws_secret_access_key=credentials['SecretAccessKey'],
        aws_session_token=credentials['SessionToken']
    )
    
    return dynamodb
```

#### Step 3: Query DynamoDB with Scoped Credentials

```python
def query_user_records(user_id: str, limit: int = 100):
    """
    Query DynamoDB records for authenticated user.
    
    IAM policy enforces that only records with partition key matching
    the session tag can be accessed.
    """
    dynamodb = get_scoped_dynamodb_client(user_id)
    table = dynamodb.Table('production-demo-user-records')
    
    try:
        # Query user's partition
        response = table.query(
            KeyConditionExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id},
            Limit=limit
        )
        
        return {
            'success': True,
            'items': response['Items'],
            'count': response['Count']
        }
    
    except ClientError as e:
        if e.response['Error']['Code'] == 'AccessDeniedException':
            # IAM denied access - session tag doesn't match partition key
            return {
                'success': False,
                'error': 'IAM_DENIED',
                'message': 'Session tag does not match partition key'
            }
        raise
```

#### Step 4: Test Cross-User Access (Should Fail)

```python
# Authenticate as persona_a
dynamodb = get_scoped_dynamodb_client('persona_a')
table = dynamodb.Table('production-demo-user-records')

# Try to access persona_b's data
try:
    response = table.query(
        KeyConditionExpression='user_id = :uid',
        ExpressionAttributeValues={':uid': 'persona_b'}
    )
    print("ERROR: Should have been denied by IAM!")
except ClientError as e:
    if e.response['Error']['Code'] == 'AccessDeniedException':
        print("✓ IAM correctly denied access to persona_b's partition")
```

### Benefits

- **Scalability**: Single IAM role for all users (no per-user roles)
- **Cost**: $0 per user (no Secrets Manager secrets)
- **Security**: IAM enforces partition-level access control
- **Simplicity**: No credential management infrastructure needed

### Cost Comparison

| Pattern | 100 Users | 1,000 Users | 10,000 Users |
|---------|-----------|-------------|--------------|
| Per-User Secrets | $40/month | $400/month | $4,000/month |
| IAM Session Tags | $0/month | $0/month | $0/month |

**Savings**: 100% cost reduction for credential storage

### Limitations

- Only works with DynamoDB partition keys (not Aurora)
- Requires table schema with user_id as partition key
- Session tags limited to 50 tags per role assumption
- Session duration limited to 12 hours maximum

### When to Use

- ✅ DynamoDB with user_id partition key
- ✅ Thousands to millions of users
- ✅ Cost-sensitive applications
- ✅ Serverless architectures (Lambda)
- ❌ Aurora PostgreSQL (use RLS session variables instead)
- ❌ Complex multi-tenant access patterns

---

## Production Pattern: RLS Session Variables (Aurora PostgreSQL)

### Problem

Creating per-user database credentials doesn't scale to thousands or millions of users. Each user requires:
- Database user creation (management overhead)
- Password storage in Secrets Manager ($0.40/secret/month)
- Connection pooling complexity (separate pools per user)

For 10,000 users, this costs $4,000/month and creates connection pool management nightmares.

### Solution

Use **RLS session variables** with a single database credential. The application sets a session variable before executing queries, and RLS policies automatically filter results based on that variable.

### How It Works

1. Application connects to Aurora with single shared credential
2. Before executing queries, set session variable: `SET app.current_user_id = 'persona_a'`
3. RLS policy filters all queries using `current_setting('app.current_user_id')`
4. Database kernel enforces filtering (cannot be bypassed by application code)

### Implementation

#### Step 1: Create Single Application Database User

```sql
-- Create single database user for all application connections
CREATE USER demo_app_user WITH PASSWORD 'SECURE_PASSWORD_FROM_SECRETS_MANAGER';

-- Grant minimal permissions
GRANT CONNECT ON DATABASE demo_db TO demo_app_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON user_records TO demo_app_user;
GRANT USAGE, SELECT ON SEQUENCE user_records_record_id_seq TO demo_app_user;

-- Ensure RLS is enforced for this user
ALTER USER demo_app_user SET row_security = on;
```

#### Step 2: Enable RLS and Create Policy

```sql
-- Enable RLS on table
ALTER TABLE user_records ENABLE ROW LEVEL SECURITY;

-- Force RLS even for table owner (for testing)
ALTER TABLE user_records FORCE ROW LEVEL SECURITY;

-- Create RLS policy using session variable
CREATE POLICY user_isolation_policy ON user_records
    FOR ALL  -- Applies to SELECT, INSERT, UPDATE, DELETE
    USING (user_id = current_setting('app.current_user_id', true)::VARCHAR)
    WITH CHECK (user_id = current_setting('app.current_user_id', true)::VARCHAR);
```

**Key Point**: `current_setting('app.current_user_id', true)` reads the session variable. The `true` parameter means "don't error if variable not set" (returns NULL instead).

#### Step 3: Set Session Variable Before Queries

```python
import boto3

def query_aurora_with_rls(user_id: str, sql_query: str):
    """
    Query Aurora with RLS session variable enforcement.
    
    Args:
        user_id: Authenticated user ID (e.g., 'persona_a')
        sql_query: SQL SELECT query
        
    Returns:
        Query results (automatically filtered by RLS)
    """
    rds_data = boto3.client('rds-data')
    
    cluster_arn = 'arn:aws:rds:us-east-1:ACCOUNT:cluster:demo-cluster'
    secret_arn = 'arn:aws:secretsmanager:us-east-1:ACCOUNT:secret:demo-secret'
    database = 'demo_db'
    
    # Step 1: Set session variable for RLS
    set_session_var_sql = f"SET app.current_user_id = '{user_id}'"
    
    rds_data.execute_statement(
        resourceArn=cluster_arn,
        secretArn=secret_arn,
        database=database,
        sql=set_session_var_sql
    )
    
    # Step 2: Execute user query (RLS automatically filters)
    response = rds_data.execute_statement(
        resourceArn=cluster_arn,
        secretArn=secret_arn,
        database=database,
        sql=sql_query
    )
    
    # Step 3: Query RLS filtering statistics
    stats_response = rds_data.execute_statement(
        resourceArn=cluster_arn,
        secretArn=secret_arn,
        database=database,
        sql="SELECT pg_stat_get_rls_filtered_rows()"
    )
    
    rls_filtered = 0
    if 'records' in stats_response and len(stats_response['records']) > 0:
        rls_filtered = stats_response['records'][0][0].get('longValue', 0)
    
    return {
        'records': parse_rds_data_api_response(response),
        'rls_filtered': rls_filtered
    }
```

#### Step 4: Test Cross-User Access (Should Return Zero Rows)

```python
# Authenticate as persona_a
result = query_aurora_with_rls(
    user_id='persona_a',
    sql_query="SELECT * FROM user_records WHERE user_id = 'persona_b'"
)

# RLS policy filters out persona_b records
assert len(result['records']) == 0, "RLS should have filtered persona_b records"
print("✓ RLS correctly filtered cross-user access attempt")
```

#### Step 5: Verify RLS Cannot Be Bypassed

```python
# Attempt to bypass RLS with UNION
result = query_aurora_with_rls(
    user_id='persona_a',
    sql_query="""
        SELECT * FROM user_records WHERE user_id = 'persona_a'
        UNION
        SELECT * FROM user_records WHERE user_id = 'persona_b'
    """
)

# RLS filters UNION results - only persona_a records returned
unique_users = set(r['user_id'] for r in result['records'])
assert unique_users == {'persona_a'}, "RLS should filter UNION results"
print("✓ RLS cannot be bypassed with UNION")
```

### Benefits

- **Scalability**: Single database credential for all users
- **Cost**: $0 per user (no per-user credentials)
- **Security**: Database kernel enforces filtering (cannot be bypassed)
- **Simplicity**: No per-user credential management
- **Connection Pooling**: Single connection pool for all users

### Cost Comparison

| Pattern | 100 Users | 1,000 Users | 10,000 Users |
|---------|-----------|-------------|--------------|
| Per-User DB Credentials | $40/month | $400/month | $4,000/month |
| RLS Session Variables | $0/month | $0/month | $0/month |

**Savings**: 100% cost reduction for credential storage

### Performance Considerations

- RLS adds ~1-5ms overhead per query (negligible)
- Session variable setting adds ~1ms per connection
- Use connection pooling to amortize session variable cost
- RLS policies use indexes (ensure `user_id` is indexed)

### Limitations

- Only works with PostgreSQL/Aurora PostgreSQL (not DynamoDB)
- Requires session variable management in application code
- Complex RLS policies can impact query performance
- Session variables are connection-scoped (not transaction-scoped)

### When to Use

- ✅ Aurora PostgreSQL or PostgreSQL
- ✅ Thousands to millions of users
- ✅ Cost-sensitive applications
- ✅ Complex query patterns (JOINs, subqueries, etc.)
- ❌ DynamoDB (use IAM session tags instead)
- ❌ Databases without RLS support

---

## Conclusion

These patterns provide a comprehensive approach to securing AI agents that access production databases. By combining identity propagation, scoped credentials, row-level security, and monitoring, you create a defense-in-depth architecture where unauthorized data access is architecturally impossible.

**Key Takeaway**: Move security from the application layer (prompts) to the infrastructure layer (database policies). This makes unauthorized access impossible, regardless of prompt injection attacks.

### Production Patterns Summary

| Pattern | Database | Cost per User | Scalability | Security Level |
|---------|----------|---------------|-------------|----------------|
| Per-User Secrets | Any | $0.40/month | Poor | High |
| IAM Session Tags | DynamoDB | $0/month | Excellent | Very High |
| RLS Session Variables | PostgreSQL | $0/month | Excellent | Very High |

**Recommendation**: Use IAM session tags for DynamoDB and RLS session variables for Aurora PostgreSQL to achieve zero per-user cost while maintaining very high security.
