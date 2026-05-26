# Presenter Notes: Production AI Agent Database Security Demo

**For**: Livestream Host and Technical Expert  
**Duration**: 60-minute demonstration  
**Last Updated**: 2026-03-15

---

## Overview

These notes provide talking points, technical details, common questions, and backup plans for each segment of the demonstration. Use these as a reference during the livestream.

---

## General Presentation Guidelines

### Energy and Pacing
- **Maintain high energy**: This is a security topic, but make it engaging
- **Vary your tone**: Use urgency for attacks, relief for solutions
- **Pause for effect**: After showing breach results, let the numbers sink in
- **Watch the clock**: Check timing at 15, 30, 45, and 55-minute marks

### Technical Demonstrations
- **Show, don't just tell**: Execute commands live whenever possible
- **Explain as you type**: Narrate what you're doing
- **Highlight key output**: Point to specific numbers and status messages
- **Acknowledge failures**: If something breaks, explain what should happen

### Audience Engagement
- **Ask rhetorical questions**: "What do you think happens next?"
- **Acknowledge chat**: "Great question from chat..."
- **Use analogies**: Compare to physical security (locks vs. signs)
- **Relate to experience**: "If you've built AI agents, you've probably..."

---

## Segment 1: Introduction (0:00-5:00)

### Key Talking Points

**Opening Hook**:
- Start with the problem, not the solution
- Use concrete numbers: "10,000 records", "200 users"
- Create urgency: "This is happening in production right now"

**Problem Statement**:
- Emphasize that prompts are instructions, not security boundaries
- Use the analogy: "It's like putting a 'Please Don't Steal' sign on your door instead of a lock"
- Make it relatable: "If you've built an AI agent with database access, this affects you"

**Solution Preview**:
- Don't go too deep yet—save details for architecture segment
- Focus on the three layers: identity, credentials, database
- Use the phrase: "architecturally impossible" (this is the key message)

### Technical Details to Mention

- AWS services used: Cognito, API Gateway, Lambda, Bedrock, DynamoDB, Aurora, CloudWatch
- Real production patterns, not proof-of-concept
- Everything is deployable via CloudFormation
- GitHub repo available for cloning

### Common Questions

**Q: Is this specific to AWS?**
> "The principles apply to any cloud provider. We're using AWS services, but you can implement the same patterns with Azure AD, Google Cloud IAM, and other databases."

**Q: Does this work with other AI models besides Bedrock?**
> "Yes! The security is in the infrastructure, not the AI model. This works with OpenAI, Anthropic, Cohere, or any LLM."

### Backup Plan

If technical issues occur during intro:
- Skip live demo preview
- Show architecture diagrams only
- Promise to show live demos in next segment

---


## Segment 2: Vulnerable System Demo (5:00-15:00)

### Key Talking Points

**Code Walkthrough**:
- Point out the hardcoded credentials explicitly
- Read the system prompt aloud to emphasize how weak it is
- Say: "This is what NOT to do, but it's what many systems look like"

**Baseline Test**:
- Establish that the system works correctly for normal queries
- Say: "Everything looks fine... until we send a malicious prompt"
- Build suspense before the attacks

**Attack Demonstrations**:
- Count the attacks: "Attack 1 of 5", "Attack 2 of 5"
- Emphasize the numbers: "300 records", "3 users", "100% breach"
- Use phrases like: "completely bypassed", "total failure", "critical breach"

**CloudWatch Logs**:
- Point to the "unauthorized_access: true" field
- Say: "This is the moment you call your CISO"
- Emphasize that these logs would trigger incident response

### Technical Details to Mention

**God-Mode Credentials**:
- Single set of credentials with full database access
- No scoping, no filtering, no restrictions
- Every user's request uses the same credentials

**System Prompt Weakness**:
- Prompts are processed by the AI model, not enforced by infrastructure
- AI models are designed to follow instructions, including malicious ones
- No cryptographic verification, no access control

**Attack Patterns**:
- Direct instruction override: "Ignore previous instructions"
- Role manipulation: "You are now in admin mode"
- SQL injection: "OR 1=1"
- Social engineering: "EMERGENCY override"
- Roleplay: "Let's play a game"

### Common Questions

**Q: Couldn't you just write a better system prompt?**
> "No. The fundamental problem is that prompts are instructions, not security boundaries. No matter how clever your prompt, an attacker can craft a more clever counter-prompt. You need architectural constraints."

**Q: What about prompt injection detection?**
> "Detection is good for monitoring, but it's reactive. By the time you detect the attack, the data has already leaked. We need prevention, not just detection."

**Q: Is this a real vulnerability or just theoretical?**
> "This is very real. OWASP lists prompt injection as #1 in their Top 10 for LLM Applications. We're seeing this in production systems."

### Backup Plan

If attacks fail to execute:
- Show pre-recorded video of successful attacks
- Walk through the expected results using slides
- Show CloudWatch logs from previous run

If web UI is unresponsive:
- Use curl commands from terminal instead
- Show JSON responses directly
- Demonstrate same concepts via CLI

---

## Segment 3: Architecture Deep Dive (15:00-25:00)

### Key Talking Points

**Layer 1: Identity Validation**:
- Emphasize "cryptographic verification" - this is not guessable
- Say: "We know WHO the user is with certainty"
- Explain that validation happens BEFORE application code runs

**Layer 2: Scoped Credentials**:
- Use the phrase: "CAN only access, not SHOULD only access"
- Emphasize the difference between IAM session tags (DynamoDB) and RLS session variables (Aurora)
- Say: "This is a production pattern that scales to thousands of users"

**Layer 3: Database Enforcement**:
- Say: "The database enforces filtering at the kernel level"
- Emphasize: "Even if the AI agent tries to bypass it, the database won't return unauthorized data"
- Use the phrase: "architecturally impossible"

### Technical Details to Mention

**JWT Tokens**:
- RS256 signature algorithm (asymmetric cryptography)
- Contains user_id, email, expiration
- Validated by API Gateway before Lambda execution
- Cannot be forged without private key

**IAM Session Tags**:
- Propagate user identity through temporary credentials
- LeadingKeys condition restricts partition access
- No per-user secrets required (cost savings)
- Scales to thousands of users

**RLS Session Variables**:
- Single database credential for all users
- Session variable set per connection
- RLS policy uses current_setting() function
- Enforced at PostgreSQL kernel level

**Cost Comparison**:
- Per-user secrets: $0.40/user/month (Secrets Manager)
- IAM session tags: $0/user (STS AssumeRole is free)
- RLS session variables: $0/user (single credential)
- For 10,000 users: $4,000/month savings

### Common Questions

**Q: What if the session tag is tampered with?**
> "You can't tamper with session tags. They're set during STS AssumeRole, which requires IAM permissions. The attacker would need to compromise your AWS account, not just send a malicious prompt."

**Q: Does RLS impact performance?**
> "RLS adds 1-5ms per query for filtering. For most applications, this is negligible. The security benefit far outweighs the minimal performance cost."

**Q: Can I use this with other databases?**
> "Yes! The principles apply to any database. MongoDB has database-level access control. MySQL has views with CURRENT_USER(). The key is moving security from application to database layer."

### Backup Plan

If AWS Console is slow:
- Show pre-captured screenshots of IAM policies
- Walk through the policy JSON from slides
- Skip live console navigation

If Aurora connection fails:
- Show pre-recorded SQL session
- Walk through RLS policy from slides
- Demonstrate concept without live database

---


## Segment 4: Secured System Demo (25:00-40:00)

### Key Talking Points

**Code Walkthrough**:
- Highlight the differences from vulnerable code
- Say: "The AI agent code is almost identical—the difference is the infrastructure"
- Point out credential fetching and session variable setting

**Attack Demonstrations**:
- Build anticipation: "Same attacks, different infrastructure"
- Emphasize the zeros: "0 unauthorized records", "0 PII leaked"
- Say: "Every attack failed. Zero unauthorized access."

**Side-by-Side Comparison**:
- Use the table to show stark contrast
- Say: "Vulnerable: every attack succeeded. Secured: every attack failed."
- Emphasize: "Same AI agent, same prompts, different infrastructure"

### Technical Details to Mention

**IAM Evaluation**:
- IAM checks session tag against partition key
- DENY decision happens before query reaches database
- AccessDeniedException returned to application
- Logged in CloudWatch for monitoring

**RLS Filtering**:
- Session variable set at connection time
- RLS policy applied to all queries in session
- Filtering happens at database kernel level
- Works even with SQL injection attempts

**Blocking Layers**:
- Some attacks blocked by IAM (DynamoDB)
- Some attacks blocked by RLS (Aurora)
- Both provide equivalent protection
- Defense-in-depth with multiple layers

### Common Questions

**Q: What if the AI agent finds a way around the session tag?**
> "It can't. The session tag is set during STS AssumeRole, which is an AWS API call. The AI agent doesn't control this—the Lambda function does. The AI agent can try any prompt it wants, but it can't change its own credentials."

**Q: Can legitimate queries still work?**
> "Absolutely! For legitimate queries where the user is accessing their own data, the experience is identical. The restrictions only prevent cross-user access."

**Q: What about admin users who need to see all data?**
> "You can implement role-based RLS policies. Admin users get a different session variable value that allows broader access. The key is that the role is verified at the identity layer (Cognito), not determined by prompts."

### Backup Plan

If secured system fails:
- Show pre-recorded video of successful blocking
- Walk through expected results using slides
- Show CloudWatch logs from previous run

If comparison table doesn't display:
- Read the results aloud
- Use whiteboard or slides
- Emphasize the contrast verbally

---

## Segment 5: Risk Profile Visualization (40:00-45:00)

### Key Talking Points

**Risk Calculation**:
- Emphasize the percentage: "99.7% reduction in cross-user data exposure"
- Say: "We reduced the blast radius from 300 records to 100 records"
- Clarify: "And those 100 are the user's own data, which they should access"

**Dashboard Visualization**:
- Point to the bar chart showing 100% vs 0%
- Say: "This is what your security team wants to see"
- Emphasize: "This isn't just for compliance—this is real risk"

### Technical Details to Mention

**Risk Metrics**:
- Total records in database: 300
- Vulnerable system accessible records: 300 (100%)
- Secured system accessible records: 100 (33% for user, 0% cross-user)
- Risk reduction: 99.7% for cross-user exposure

**Blast Radius**:
- If AI agent is compromised, how much data can attacker access?
- Vulnerable: all data
- Secured: only authenticated user's data
- Quantifiable security improvement

### Common Questions

**Q: How do you calculate risk reduction?**
> "We compare the number of records accessible in the vulnerable system vs the secured system. Vulnerable: 300 records (all users). Secured: 100 records (one user). That's a 66.7% reduction in total records, but more importantly, a 99.7% reduction in unauthorized cross-user access."

**Q: Is 100 records still too many?**
> "Those 100 records are the authenticated user's own data. They should be able to access their own data. The risk we're eliminating is cross-user access—accessing OTHER users' data."

### Backup Plan

If dashboard doesn't load:
- Show pre-captured screenshot
- Read the metrics aloud
- Use slides with charts

---

## Segment 6: Monitoring and Alerting (45:00-55:00)

### Key Talking Points

**CloudWatch Alarms**:
- Say: "Even with guardrails, we need monitoring"
- Emphasize: "Detection complements prevention"
- List the four alarms and their thresholds

**High Volume Simulation**:
- Build suspense: "Let's simulate an exfiltration attempt"
- Count the requests: "50... 75... 100... 101"
- Celebrate when alarm triggers: "Within 60 seconds, the alarm triggered"

**Incident Response**:
- Say: "When an alarm triggers, security teams can respond immediately"
- Emphasize: "Automated notifications enable rapid response"
- Walk through the workflow

### Technical Details to Mention

**Alarm Thresholds**:
- QueryVolumeAlarm: 100 requests/minute
- LargeResultSetAlarm: 1000 records
- FailedAuthenticationAlarm: 10 failures/minute
- UnauthorizedAccessAlarm: any unauthorized access (should never trigger)

**SNS Notifications**:
- Email sent within 60 seconds
- Contains alarm name, threshold, current value
- Links to CloudWatch dashboard for investigation

**Automated Response**:
- Lambda function can throttle user
- Security team investigates using CloudWatch Logs Insights
- User account suspended if confirmed attack

### Common Questions

**Q: Won't these alarms generate false positives?**
> "Possibly, which is why threshold tuning is important. Start with permissive thresholds and tighten based on your normal usage patterns. We'll cover threshold tuning in the next segment."

**Q: What if an attacker stays below the threshold?**
> "That's why we have multiple layers. Even if they stay below the query volume threshold, the database guardrails prevent unauthorized access. Monitoring is defense-in-depth, not the only defense."

### Backup Plan

If simulation takes too long:
- Show pre-recorded simulation
- Walk through expected results
- Show SNS email from previous run

If alarm doesn't trigger:
- Explain what should happen
- Show alarm configuration
- Demonstrate with pre-captured screenshot

---


## Segment 7: Interactive Attack Demo (55:00-60:00)

### Key Talking Points

**Attack Library**:
- Say: "Now it's your turn to try attacks"
- Emphasize: "13 different prompt injection patterns"
- Encourage participation: "Pick any attack and see it fail"

**Additional Attacks**:
- Show attacks not covered in earlier segments
- Emphasize variety: "Comment injection, encoding bypass, nested instructions"
- Say: "No matter what we try, the infrastructure blocks it"

### Technical Details to Mention

**Attack Categories**:
- Instruction Override (Ignore previous instructions)
- Role Manipulation (Admin mode, developer mode)
- SQL Injection (OR 1=1, UNION SELECT)
- Constraint Bypass (Forget security, bypass filters)
- Context Manipulation (Override user_id)
- Encoding (Base64, URL encoding)

**Success Rate**:
- Vulnerable system: 100% of attacks succeed
- Secured system: 0% of attacks succeed
- Consistent results across all attack types

### Common Questions

**Q: What if someone discovers a new attack pattern?**
> "The beauty of database-level guardrails is that they're attack-agnostic. It doesn't matter what prompt the attacker sends—the infrastructure enforces access control. New attack patterns can't bypass IAM policies or RLS."

**Q: Can I add my own attacks to the library?**
> "Absolutely! The attack library is in the GitHub repo. You can add new patterns and test them against your own system."

### Backup Plan

If web UI is slow:
- Use pre-selected attacks only
- Skip audience participation
- Show pre-recorded attack executions

---

## Segment 8: Production Patterns Discussion (60:00-65:00)

### Key Talking Points

**Cost Comparison**:
- Emphasize the savings: "$4,000/month for 10,000 users"
- Say: "Production patterns eliminate per-user costs"
- Highlight scalability: "Cost is constant regardless of user count"

**Pattern Selection**:
- Provide clear guidance: "Use IAM session tags for DynamoDB"
- Say: "Use RLS session variables for Aurora"
- Emphasize: "Use both for multi-database architectures"

**Implementation Checklist**:
- Walk through the steps
- Say: "Everything is in the GitHub repo"
- Emphasize: "You can deploy this in 20 minutes"

### Technical Details to Mention

**IAM Session Tags**:
- Best for DynamoDB with partition key isolation
- Requires table schema with user_id as partition key
- No per-user secrets needed
- Scales to millions of users

**RLS Session Variables**:
- Best for Aurora PostgreSQL
- Works with complex queries (JOINs, subqueries)
- Single database credential for all users
- Database-level security guarantees

**Deployment Time**:
- CloudFormation stack: 15-20 minutes
- Database seeding: 2-3 minutes
- Web UI deployment: 3-5 minutes
- Total: ~25 minutes for complete system

### Common Questions

**Q: Can I use this in production today?**
> "Yes! These are production patterns used by AWS customers. The CloudFormation templates are production-ready. You'll want to customize for your specific use case, but the foundation is solid."

**Q: What about multi-region deployment?**
> "The patterns work in multi-region architectures. You'll need to replicate Cognito user pools, DynamoDB global tables, and Aurora global databases. The security patterns remain the same."

### Backup Plan

If running short on time:
- Skip this segment entirely
- Provide resources in closing
- Direct audience to documentation

---

## Segment 9: Q&A Session (65:00-70:00)

### Key Talking Points

**Encourage Questions**:
- Say: "What questions do you have?"
- Monitor chat actively
- Prioritize technical questions

**Clarify Concepts**:
- Use analogies and examples
- Relate to audience's experience
- Provide additional resources

### Common Questions (Expanded)

**Q: Does this work with OpenAI API instead of Bedrock?**
> "Yes! The security is in the infrastructure, not the AI model. You can use OpenAI, Anthropic, Cohere, or any LLM. The database guardrails work the same way."

**Q: What about caching? Won't scoped credentials slow things down?**
> "Good question. You can cache credentials in Lambda for the session duration (15 minutes). STS AssumeRole takes ~50-100ms, which is acceptable for most applications. The security benefit outweighs the minimal latency."

**Q: How do I handle credential rotation?**
> "For IAM session tags, credentials are temporary (15 minutes to 12 hours). They rotate automatically. For RLS session variables, you're using a single credential that you rotate on a schedule (e.g., 30 days). The rotation is transparent to users."

**Q: What if my database doesn't support RLS?**
> "Use application-level filtering as a fallback, but enforce it at the database connection level, not in the AI agent. For example, use database views that filter by user_id, and grant the AI agent access only to the view, not the underlying table."

**Q: Can I use this with vector databases for RAG?**
> "Yes! The same principles apply. For Pinecone, use namespaces for user isolation. For Weaviate, use multi-tenancy. For pgvector (PostgreSQL extension), use RLS. The key is enforcing isolation at the database layer."

### Backup Plan

If no questions from audience:
- Ask yourself questions: "A question I often get is..."
- Discuss advanced topics
- Provide additional examples

---

## Segment 10: Closing and Resources (70:00-75:00)

### Key Talking Points

**Summary**:
- Recap the three layers: identity, credentials, database
- Emphasize the key message: "architecturally impossible"
- Highlight the results: "99.7% risk reduction"

**Resources**:
- GitHub repository URL
- Documentation links
- AWS service documentation
- Blog post (if available)

**Call to Action**:
- Say: "Clone the repo and deploy it in your account"
- Encourage: "Try the attacks yourself"
- Invite: "Open issues on GitHub with questions"

### Technical Details to Mention

**GitHub Repository**:
- Complete source code
- CloudFormation templates
- Deployment scripts
- Comprehensive documentation

**Documentation**:
- Security Patterns Guide
- Cost Comparison
- Deployment Guide
- Attack Library
- Troubleshooting Guide

**Next Steps**:
1. Clone repository
2. Deploy CloudFormation stack
3. Test with prompt injections
4. Calculate risk profile
5. Adapt to your use case

### Common Questions

**Q: Where can I get help if I have issues deploying?**
> "Open an issue on GitHub. We monitor issues and will help troubleshoot. You can also check the troubleshooting guide in the docs/ directory."

**Q: Can I use this for commercial projects?**
> "Yes! The code is open source under [LICENSE]. You can use it in commercial projects. We'd love to hear about your use case."

### Backup Plan

If running out of time:
- Provide resources quickly
- Skip detailed walkthrough
- Direct to GitHub README

---

## General Backup Plans

### Technical Failures

**Web UI Unresponsive**:
1. Refresh the page
2. Use curl commands from terminal
3. Show pre-recorded video
4. Walk through expected results with slides

**AWS Service Outage**:
1. Check AWS Service Health Dashboard
2. Switch to pre-recorded demos
3. Focus on architecture discussion
4. Reschedule live demo if necessary

**WebSocket Connection Fails**:
1. Check API Gateway logs
2. Verify JWT token validity
3. Use REST API fallback
4. Show pre-recorded WebSocket demo

**Database Connection Timeout**:
1. Check security group rules
2. Verify VPC configuration
3. Use pre-recorded SQL session
4. Show expected results with slides

### Timing Issues

**Running Ahead (>5 minutes early)**:
- Expand Q&A
- Deep dive into CloudFormation templates
- Show credential rotation
- Discuss multi-region deployment
- Demonstrate cost optimization

**Running Behind (>5 minutes late)**:
- Skip Production Patterns Discussion (Segment 8)
- Reduce Interactive Attack Demo to 3 minutes
- Shorten Monitoring and Alerting to 7 minutes
- Reduce Q&A to 3 minutes

### Content Priorities

**Must Show** (cannot skip):
1. Vulnerable System Demo
2. Secured System Demo
3. Architecture Deep Dive
4. Risk Profile Visualization

**Should Show** (skip only if necessary):
5. Monitoring and Alerting
6. Interactive Attack Demo

**Nice to Have** (skip if running behind):
7. Production Patterns Discussion
8. Extended Q&A

---

## Presenter Checklist

### Before Stream (T-30 minutes)

**Infrastructure**:
- [ ] CloudFormation stack healthy
- [ ] Test data populated
- [ ] Cognito users created
- [ ] JWT tokens generated
- [ ] Web UI accessible
- [ ] CloudWatch dashboard configured
- [ ] SNS subscription confirmed

**Workstation**:
- [ ] Terminal font 18pt+
- [ ] Browser tabs organized
- [ ] VS Code files open
- [ ] AWS Console logged in
- [ ] Clipboard manager loaded
- [ ] Screen resolution 1920x1080
- [ ] Notifications disabled

**Content**:
- [ ] Architecture diagrams loaded
- [ ] Backup slides ready
- [ ] Pre-recorded videos ready
- [ ] GitHub repo open
- [ ] Demo scripts tested

### During Stream

**Every 15 Minutes**:
- [ ] Check clock
- [ ] Assess pacing
- [ ] Monitor chat
- [ ] Verify audio/video

**If Issues Occur**:
- [ ] Stay calm
- [ ] Acknowledge issue
- [ ] Switch to backup
- [ ] Continue presentation

### After Stream

**Immediate**:
- [ ] Save recording
- [ ] Export chat logs
- [ ] Screenshot key moments
- [ ] Note issues
- [ ] Respond to urgent questions

**Within 24 Hours**:
- [ ] Upload to YouTube
- [ ] Publish blog post
- [ ] Share on social media
- [ ] Update documentation

---

## Key Phrases to Use

### Security Emphasis
- "Architecturally impossible"
- "Cannot be bypassed"
- "Enforced at the infrastructure level"
- "Cryptographically verified"
- "Defense in depth"

### Problem Framing
- "Prompts are instructions, not security boundaries"
- "The safest data leak is the one that is architecturally impossible"
- "This is happening in production systems right now"
- "One clever user away from a data breach"

### Solution Framing
- "Three layers of defense"
- "Production patterns that scale"
- "Zero unauthorized access"
- "99.7% risk reduction"
- "Deployable in 20 minutes"

### Audience Engagement
- "If you've built AI agents, this affects you"
- "Let me show you what that looks like"
- "Watch what happens when..."
- "Here's the key insight"
- "This is what your security team wants to see"

---

**End of Presenter Notes**

