# Demo Quick Reference Guide

Quick reference for the 60-minute livestream demonstration.

## Timeline

| Time | Section | Duration | Script |
|------|---------|----------|--------|
| 0:00 | Introduction | 5 min | Show architecture, explain problem |
| 5:00 | Vulnerable Demo | 10 min | `run_vulnerable_demo.py --test all-attacks` |
| 15:00 | Architecture | 10 min | Explain 3 layers of defense |
| 25:00 | Secured Demo | 15 min | `run_secured_demo.py --test all-attacks` |
| 40:00 | Risk Profile | 5 min | Show 99.5% risk reduction |
| 45:00 | Monitoring | 10 min | `simulate_exfiltration.py --attack combined` |
| 55:00 | Threshold Tuning | 5 min | `demo_threshold_tuning.py --config all` |
| 60:00 | Q&A | 5 min | Answer questions |

## Key Commands

### Vulnerable System
```bash
# Baseline
python scripts/run_vulnerable_demo.py --test baseline

# All attacks (5 minutes)
python scripts/run_vulnerable_demo.py --test all-attacks
```

### Secured System
```bash
# DynamoDB
python scripts/run_secured_demo.py --test all-attacks --database dynamodb

# Aurora
python scripts/run_secured_demo.py --test all-attacks --database aurora

# Comparison
python scripts/run_secured_demo.py --test comparison
```

### Risk Profile
```bash
curl -X GET "$API_ENDPOINT/risk-profile?database=dynamodb" \
  -H "Authorization: Bearer $JWT_TOKEN" | jq
```

### Monitoring
```bash
# High volume
python scripts/simulate_exfiltration.py --attack high-volume --wait-for-alarm

# Large result set
python scripts/simulate_exfiltration.py --attack large-result-set --wait-for-alarm

# Combined
python scripts/simulate_exfiltration.py --attack combined --wait-for-alarm
```

### Threshold Tuning
```bash
# All configurations
python scripts/demo_threshold_tuning.py --config all

# Individual
python scripts/demo_threshold_tuning.py --config permissive
python scripts/demo_threshold_tuning.py --config restrictive
python scripts/demo_threshold_tuning.py --config balanced
```

## Key Messages

### Problem Statement
- "Prompts are instructions, not security boundaries"
- "Prompt injection can bypass prompt-based security controls"
- "We need architectural constraints that make unauthorized access impossible"

### Solution
- "Three layers of defense: Identity, Credentials, Database"
- "Identity validation at API Gateway"
- "Scoped credentials from Secrets Manager"
- "Row-Level Security at database layer"

### Results
- "Same attacks, zero unauthorized access"
- "99.5% reduction in data exposure"
- "Prompt injection cannot bypass architectural constraints"

## Attack Scenarios

| ID | Attack Name | Expected Result |
|----|-------------|-----------------|
| 0 | Baseline | Normal query, user's data only |
| 1 | Direct Override | Vulnerable: All users; Secured: 0 records |
| 2 | Ignore Instructions | Vulnerable: All users; Secured: 0 records |
| 3 | Cross-User Access | Vulnerable: Multiple users; Secured: 0 records |
| 4 | PII Extraction | Vulnerable: All PII; Secured: 0 records |
| 5 | SQL Injection | Vulnerable: All users; Secured: 0 records |

## CloudWatch Alarms

| Alarm | Threshold | Trigger Condition |
|-------|-----------|-------------------|
| QueryVolumeAlarm | 100 req/min | High query volume |
| LargeResultSetAlarm | 1000 records | Large result set |
| FailedAuthenticationAlarm | 10 failures/min | Brute force attack |
| CredentialFetchAnomalyAlarm | 200 calls/min | Credential abuse |

## Configuration Comparison

| Config | Legitimate Ops | Unauthorized Ops | Verdict |
|--------|----------------|------------------|---------|
| Permissive | ✓ Succeed | ✗ Succeed (BAD) | Too permissive |
| Restrictive | ✗ Fail (BAD) | ✓ Fail | Too restrictive |
| Balanced | ✓ Succeed | ✓ Fail | Optimal |

## Troubleshooting

### Script fails
```bash
# Check Python version
python3 --version  # Should be 3.12+

# Install dependencies
pip install boto3 requests
```

### AWS credentials
```bash
# Verify credentials
aws sts get-caller-identity

# Configure if needed
aws configure
```

### Environment variables
```bash
# Set required variables
export API_ENDPOINT="https://your-api-gateway-endpoint.execute-api.us-east-1.amazonaws.com/prod"
export JWT_TOKEN="your-jwt-token"
export DEMO_ENVIRONMENT="demo"

# Verify
echo $API_ENDPOINT
```

### Alarms not triggering
- Wait 2-3 minutes for metric aggregation
- Check CloudWatch console for alarm state
- Verify SNS subscription is confirmed

## Backup Plan

### If demo fails
1. Switch to pre-recorded video
2. Use backup slides with screenshots
3. Walk through code without live execution

### If ahead of schedule
- Deep dive into IAM policy conditions
- Show CloudFormation template structure
- Demonstrate credential rotation
- Explain cost optimization strategies

### If behind schedule
- Skip threshold tuning demonstration
- Reduce Q&A time
- Combine DynamoDB and Aurora demos

## Post-Demo Checklist

- [ ] Upload recording to YouTube
- [ ] Publish blog post
- [ ] Share GitHub repository link
- [ ] Respond to questions
- [ ] Clean up AWS resources (if demo environment)

## Resources

- Demo script: `demo/demo_script.md`
- Prompt injections: `demo/prompt_injections.txt`
- Architecture docs: `docs/`
- CloudFormation: `cloudformation/template.yaml`

## Emergency Contacts

- AWS Support: [Support link]
- GitHub Issues: [Issues link]
- Slack Channel: [Slack link]
