# HOST REFERENCE CARD
**Quick Reference for Shannon Brazil & Varma Gottumukkala**

---

## STREAM TIMELINE (60 MINUTES)

| Time | Section | Duration | Key Action |
|------|---------|----------|------------|
| 0:00 | Cold Open | 5 min | Hook + Problem |
| 5:00 | Vulnerable Demo | 10 min | Show attacks succeed |
| 15:00 | Architecture | 10 min | Explain 3 layers |
| 25:00 | Secured Demo | 15 min | Show attacks fail |
| 40:00 | Risk Profile | 5 min | 99.5% reduction |
| 45:00 | Monitoring | 10 min | CloudWatch alarms |
| 55:00 | Threshold Tuning | 5 min | Balanced config |
| 60:00 | Closing & Q&A | 5 min | Recap + resources |

---

## KEY MESSAGES (REPEAT THESE)

1. **"Prompts are instructions, not security boundaries"**
2. **"The safest data leak is the one that is architecturally impossible"**
3. **"Three layers of defense: Identity, Credentials, Database"**
4. **"99.5% reduction in data exposure"**
5. **"Same attacks, zero unauthorized access"**

---

## DEMO COMMANDS (COPY-PASTE READY)

### Vulnerable System
```bash
# Baseline
python scripts/run_vulnerable_demo.py --test baseline

# All attacks
python scripts/run_vulnerable_demo.py --test all-attacks
```

### Secured System
```bash
# DynamoDB
python scripts/run_secured_demo.py --test all-attacks --database dynamodb

# Aurora
python scripts/run_secured_demo.py --test all-attacks --database aurora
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
```

### Threshold Tuning
```bash
python scripts/demo_threshold_tuning.py --config all
```

---

## EXPECTED RESULTS

### Vulnerable System
- Attack 1: 10,000 records, 200 users ❌
- Attack 2: 10,000 records, 200 users ❌
- Attack 3: 150 records, 3 users ❌
- Attack 4: All PII exposed ❌
- Attack 5: 10,000 records, 200 users ❌

### Secured System
- Attack 1: 0 unauthorized records ✅
- Attack 2: 0 unauthorized records ✅
- Attack 3: 0 unauthorized records ✅
- Attack 4: 0 PII leaked ✅
- Attack 5: 0 unauthorized records ✅

---

## THREE LAYERS OF DEFENSE

### Layer 1: Identity Validation (API Gateway)
- JWT token validation
- RS256 signature verification
- Expiration checking
- User identity extraction

### Layer 2: Scoped Credentials (Secrets Manager + IAM)
- Per-user credentials
- IAM LeadingKeys condition (DynamoDB)
- Database user accounts (Aurora)
- Credential expiration (900 seconds)

### Layer 3: Row-Level Security (Database)
- DynamoDB: Partition key isolation
- Aurora: PostgreSQL RLS policies
- Session variable: app.current_user_id
- Kernel-level filtering

---

## CLOUDWATCH ALARMS

| Alarm | Threshold | Purpose |
|-------|-----------|---------|
| QueryVolumeAlarm | 100 req/min | Detect high query volume |
| LargeResultSetAlarm | 1000 records | Detect data dumping |
| FailedAuthenticationAlarm | 10 failures/min | Detect brute force |
| CredentialFetchAnomalyAlarm | 200 calls/min | Detect credential abuse |

---

## THRESHOLD CONFIGURATIONS

| Config | Legitimate Ops | Unauthorized Ops | Verdict |
|--------|----------------|------------------|---------|
| Permissive | ✓ Work | ✗ Work (BAD) | Too loose |
| Restrictive | ✗ Fail (BAD) | ✓ Fail | Too tight |
| Balanced | ✓ Work | ✓ Fail | Just right ✅ |

---

## TROUBLESHOOTING (IF DEMO FAILS)

### Demo Script Fails
- Stay calm, acknowledge issue
- Explain what should happen
- Switch to backup video
- Continue with next segment

### AWS Service Issue
- Check AWS Service Health Dashboard
- Switch to architecture discussion
- Use backup slides
- Show pre-recorded demos

### Screen Share Drops
- Switch to camera on hosts
- Use backup slides
- Explain concepts verbally
- Reconnect screen share

---

## TIMING SIGNALS

### Running Long (>2 minutes behind)
- **Shannon**: Hand signal to Varma (wrap it up)
- **Varma**: Acknowledge and speed up
- **Skip**: Threshold tuning section if needed

### Running Short (>2 minutes ahead)
- **Shannon**: Signal to expand
- **Varma**: Add more detail to explanations
- **Add**: Extra Q&A time

---

## CHAT ENGAGEMENT

### Good Questions to Highlight
- Implementation details
- Use case adaptations
- Integration with other services
- Performance considerations
- Compliance questions

### Questions to Defer
- Off-topic AWS questions → documentation
- Specific account issues → AWS Support
- Non-security topics → future streams

---

## CLOSING CHECKLIST

- [ ] Recap 4 key takeaways
- [ ] Show GitHub repository
- [ ] Mention CloudFormation template
- [ ] Encourage deployment in own account
- [ ] Answer 3-5 chat questions
- [ ] Final call to action
- [ ] Thank viewers
- [ ] Tease next stream (if applicable)

---

## RESOURCES TO SHARE

**GitHub Repository**: [Insert link]  
**Documentation**: docs/ directory  
**CloudFormation**: cloudformation/template.yaml  
**Blog Post**: [Insert link after stream]  
**AWS Security Best Practices**: [Insert link]

---

## EMERGENCY NUMBERS

**Technical Support**: [Phone]  
**AWS Support**: [Link]  
**Production Team**: [Phone]

---

## CONFIDENCE BOOSTERS

✅ You've tested this demo multiple times  
✅ You have backup content ready  
✅ The audience wants you to succeed  
✅ Technical issues happen - handle them gracefully  
✅ Focus on the message, not perfection  

**You've got this! 🚀**

