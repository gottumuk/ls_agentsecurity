# Cost Comparison: Security Patterns for AI Agent Database Access

This document provides a detailed cost analysis of different security patterns for AI agents accessing production databases. The analysis compares per-user secrets, IAM session tags, and RLS session variables across different user scales.

## Executive Summary

| Pattern | 100 Users | 1,000 Users | 10,000 Users | 100,000 Users |
|---------|-----------|-------------|--------------|---------------|
| **Per-User Secrets** | $40/mo | $400/mo | $4,000/mo | $40,000/mo |
| **IAM Session Tags** | $0/mo | $0/mo | $0/mo | $0/mo |
| **RLS Session Variables** | $0/mo | $0/mo | $0/mo | $0/mo |

**Key Finding**: Production patterns (IAM session tags and RLS session variables) eliminate per-user costs entirely, saving $40,000/month for 100,000 users compared to per-user secrets.

---

## Pattern 1: Per-User Secrets (Anti-Pattern)

### Cost Breakdown

**AWS Secrets Manager Pricing**:
- $0.40 per secret per month
- $0.05 per 10,000 API calls

**Per-User Costs**:
- Each user requires 1 secret for database credentials
- Secrets must be rotated regularly (30-day interval recommended)
- Credential retrieval on every Lambda invocation

### Monthly Cost Calculation

| Users | Secrets Cost | API Calls (est.) | Total Monthly Cost |
|-------|--------------|------------------|-------------------|
| 100 | $40 | $5 | **$45** |
| 1,000 | $400 | $50 | **$450** |
| 10,000 | $4,000 | $500 | **$4,500** |
| 100,000 | $40,000 | $5,000 | **$45,000** |

**Assumptions**:
- 100 queries per user per month
- Credentials cached in Lambda for 5 minutes
- 30-day credential rotation

### Additional Costs

1. **IAM Role Management**:
   - Creating per-user IAM roles (no direct cost, but management overhead)
   - IAM policy storage (free up to 5,000 policies)

2. **Operational Overhead**:
   - Credential rotation automation
   - Secret lifecycle management
   - Monitoring and alerting for failed rotations

3. **Performance Impact**:
   - Secrets Manager API latency: ~100-200ms per call
   - Credential retrieval on cold start: ~200-300ms

### Total Cost of Ownership (TCO)

| Component | 100 Users | 1,000 Users | 10,000 Users |
|-----------|-----------|-------------|--------------|
| Secrets Manager | $45/mo | $450/mo | $4,500/mo |
| Engineering Time | $500/mo | $1,000/mo | $2,000/mo |
| **Total TCO** | **$545/mo** | **$1,450/mo** | **$6,500/mo** |

---

## Pattern 2: IAM Session Tags (Production Pattern)

### Cost Breakdown

**AWS STS Pricing**:
- AssumeRole API calls: **FREE**
- Session tags: **FREE**
- Temporary credentials: **FREE**

**Per-User Costs**:
- $0 per user (no per-user resources)
- Single shared IAM role for all users
- Session tags propagate user identity

### Monthly Cost Calculation

| Users | IAM Role Cost | STS API Calls | Total Monthly Cost |
|-------|---------------|---------------|-------------------|
| 100 | $0 | $0 | **$0** |
| 1,000 | $0 | $0 | **$0** |
| 10,000 | $0 | $0 | **$0** |
| 100,000 | $0 | $0 | **$0** |

**Key Point**: Cost is **constant** regardless of user count.

### Additional Costs

1. **DynamoDB Costs** (same for all patterns):
   - On-demand pricing: $1.25 per million read requests
   - Storage: $0.25 per GB-month

2. **Lambda Costs** (same for all patterns):
   - $0.20 per 1 million requests
   - $0.0000166667 per GB-second

### Performance Impact

- AssumeRole latency: ~50-100ms
- No credential retrieval from Secrets Manager
- Credentials cached in Lambda for session duration (15 minutes)

### Total Cost of Ownership (TCO)

| Component | 100 Users | 1,000 Users | 10,000 Users |
|-----------|-----------|-------------|--------------|
| IAM Session Tags | $0/mo | $0/mo | $0/mo |
| Engineering Time | $200/mo | $200/mo | $200/mo |
| **Total TCO** | **$200/mo** | **$200/mo** | **$200/mo** |

**Savings vs. Per-User Secrets**: $345/mo (100 users), $1,250/mo (1,000 users), $6,300/mo (10,000 users)

---

## Pattern 3: RLS Session Variables (Production Pattern)

### Cost Breakdown

**Aurora PostgreSQL Pricing**:
- Database instance: $0.082/hour for db.t4g.medium (~$60/month)
- Storage: $0.10 per GB-month
- I/O: $0.20 per 1 million requests

**Per-User Costs**:
- $0 per user (single database credential)
- Single connection pool for all users
- Session variables set per connection

### Monthly Cost Calculation

| Users | DB Credential Cost | Connection Pool | Total Monthly Cost |
|-------|-------------------|-----------------|-------------------|
| 100 | $0 | $0 | **$0** |
| 1,000 | $0 | $0 | **$0** |
| 10,000 | $0 | $0 | **$0** |
| 100,000 | $0 | $0 | **$0** |

**Key Point**: Cost is **constant** regardless of user count.

### Additional Costs

1. **Aurora Cluster Costs** (same for all patterns):
   - db.t4g.medium instance: ~$60/month
   - Storage (100 GB): ~$10/month
   - I/O (1M requests): ~$0.20/month

2. **RDS Data API Costs**:
   - $0.35 per 1 million requests
   - Included in Aurora Serverless v2 pricing

### Performance Impact

- Session variable setting: ~1ms per connection
- RLS filtering overhead: ~1-5ms per query
- Connection pooling amortizes session variable cost

### Total Cost of Ownership (TCO)

| Component | 100 Users | 1,000 Users | 10,000 Users |
|-----------|-----------|-------------|--------------|
| RLS Session Variables | $0/mo | $0/mo | $0/mo |
| Engineering Time | $200/mo | $200/mo | $200/mo |
| **Total TCO** | **$200/mo** | **$200/mo** | **$200/mo** |

**Savings vs. Per-User Secrets**: $345/mo (100 users), $1,250/mo (1,000 users), $6,300/mo (10,000 users)

---

## Cost Comparison Summary

### Direct Costs (AWS Services Only)

| Pattern | 100 Users | 1,000 Users | 10,000 Users | 100,000 Users |
|---------|-----------|-------------|--------------|---------------|
| Per-User Secrets | $45/mo | $450/mo | $4,500/mo | $45,000/mo |
| IAM Session Tags | $0/mo | $0/mo | $0/mo | $0/mo |
| RLS Session Variables | $0/mo | $0/mo | $0/mo | $0/mo |

### Total Cost of Ownership (Including Engineering)

| Pattern | 100 Users | 1,000 Users | 10,000 Users | 100,000 Users |
|---------|-----------|-------------|--------------|---------------|
| Per-User Secrets | $545/mo | $1,450/mo | $6,500/mo | $65,000/mo |
| IAM Session Tags | $200/mo | $200/mo | $200/mo | $200/mo |
| RLS Session Variables | $200/mo | $200/mo | $200/mo | $200/mo |

### Annual Savings (Production Patterns vs. Per-User Secrets)

| Users | Annual Savings |
|-------|----------------|
| 100 | $4,140 |
| 1,000 | $15,000 |
| 10,000 | $75,600 |
| 100,000 | $778,800 |

---

## Cost Calculator

Use this calculator to estimate costs for your specific use case:

### Input Parameters

- **Number of Users**: _____
- **Queries per User per Month**: _____
- **Credential Rotation Frequency (days)**: _____
- **Lambda Invocations per Month**: _____

### Per-User Secrets Cost

```
Secrets Cost = Number of Users × $0.40
API Calls Cost = (Lambda Invocations / 10,000) × $0.05
Total Monthly Cost = Secrets Cost + API Calls Cost
```

### IAM Session Tags Cost

```
Total Monthly Cost = $0
```

### RLS Session Variables Cost

```
Total Monthly Cost = $0
```

---

## Break-Even Analysis

### When Does Per-User Secrets Make Sense?

**Never** for production systems at scale. The only scenario where per-user secrets might be acceptable:

- **Proof of Concept**: < 10 users, temporary deployment
- **Legacy Systems**: Already using per-user secrets, migration cost too high
- **Compliance Requirements**: Specific regulations require per-user credentials (rare)

### When to Use IAM Session Tags

- ✅ DynamoDB with user_id partition key
- ✅ 100+ users
- ✅ Cost-sensitive applications
- ✅ Serverless architectures (Lambda)
- ✅ Rapid scaling requirements

### When to Use RLS Session Variables

- ✅ Aurora PostgreSQL or PostgreSQL
- ✅ 100+ users
- ✅ Complex query patterns (JOINs, subqueries)
- ✅ Cost-sensitive applications
- ✅ Need for database-level security guarantees

---

## Real-World Example: 10,000 User Application

### Scenario

- 10,000 active users
- 100 queries per user per month (1M total queries)
- 30-day credential rotation
- Lambda invocations: 1M per month

### Cost Comparison

| Pattern | Monthly Cost | Annual Cost | 5-Year Cost |
|---------|--------------|-------------|-------------|
| Per-User Secrets | $4,500 | $54,000 | $270,000 |
| IAM Session Tags | $0 | $0 | $0 |
| RLS Session Variables | $0 | $0 | $0 |

**5-Year Savings**: $270,000 by using production patterns

### Additional Benefits

1. **Reduced Operational Complexity**:
   - No credential rotation automation needed
   - No secret lifecycle management
   - No monitoring for failed rotations

2. **Improved Performance**:
   - No Secrets Manager API latency
   - Faster Lambda cold starts
   - Better connection pooling

3. **Better Security**:
   - IAM/database enforces access control (not application code)
   - Reduced attack surface (no secrets to steal)
   - Automatic enforcement (cannot be bypassed)

---

## Migration Path

### From Per-User Secrets to Production Patterns

#### Phase 1: Implement New Pattern (Parallel)

1. Deploy IAM session tags or RLS session variables
2. Test with subset of users (10%)
3. Verify security and performance

#### Phase 2: Gradual Migration

1. Route 25% of traffic to new pattern
2. Monitor for issues
3. Increase to 50%, then 75%, then 100%

#### Phase 3: Cleanup

1. Delete per-user secrets from Secrets Manager
2. Delete per-user IAM roles
3. Remove credential rotation automation

#### Estimated Migration Time

- Small (< 1,000 users): 1-2 weeks
- Medium (1,000-10,000 users): 2-4 weeks
- Large (> 10,000 users): 4-8 weeks

#### Migration Cost

- Engineering time: 40-80 hours
- Testing and validation: 20-40 hours
- Total cost: $6,000-$12,000 (one-time)

**ROI**: Break-even in 1-2 months for 10,000 users

---

## Conclusion

Production patterns (IAM session tags and RLS session variables) provide:

1. **Zero per-user cost**: Eliminates $0.40/user/month Secrets Manager cost
2. **Linear scaling**: Cost remains constant as user base grows
3. **Better security**: Database-level enforcement cannot be bypassed
4. **Reduced complexity**: No credential management infrastructure needed
5. **Improved performance**: No Secrets Manager API latency

**Recommendation**: Always use production patterns for applications with 100+ users. The cost savings and security benefits far outweigh the initial implementation effort.

### Quick Decision Matrix

| Your Situation | Recommended Pattern |
|----------------|---------------------|
| DynamoDB + 100+ users | IAM Session Tags |
| Aurora PostgreSQL + 100+ users | RLS Session Variables |
| < 100 users (POC) | Per-User Secrets (acceptable) |
| Legacy system | Migrate to production patterns |

---

## Additional Resources

- [AWS Secrets Manager Pricing](https://aws.amazon.com/secrets-manager/pricing/)
- [AWS STS Pricing](https://aws.amazon.com/iam/pricing/) (AssumeRole is free)
- [DynamoDB Pricing](https://aws.amazon.com/dynamodb/pricing/)
- [Aurora PostgreSQL Pricing](https://aws.amazon.com/rds/aurora/pricing/)
- [Security Patterns Documentation](./security_patterns.md)

---

**Last Updated**: 2025-01-XX  
**Version**: 1.0  
**Author**: AI Agent Security Demo Team
