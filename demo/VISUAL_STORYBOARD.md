# VISUAL STORYBOARD
**Shot-by-Shot Visual Guide for Camera Operators and Technical Director**

---

## STORYBOARD LEGEND

**Camera Codes**:
- `CAM1` = Shannon (Host) - Medium shot
- `CAM2` = Varma (Technical Expert) - Medium shot
- `CAM3` = Screen Share (Varma's workstation)
- `CAM4` = Split Screen (Host + Screen Share)
- `TITLE` = Title card or graphic overlay

**Duration Format**: `[MM:SS]` = Minutes:Seconds

---

## SEGMENT 1: COLD OPEN & INTRODUCTION

### Shot 1: The Hook [0:00-0:15]
```
┌─────────────────────────────────────┐
│                                     │
│         CAM1: SHANNON               │
│      (Direct to camera)             │
│                                     │
│  "Your AI agent just accessed       │
│   10,000 customer records..."       │
│                                     │
│  LOWER THIRD: Shannon Brazil, Host  │
└─────────────────────────────────────┘
```
**Lighting**: Bright, professional  
**Tone**: Urgent, attention-grabbing  
**Audio**: Shannon mic only

---

### Shot 2: The Problem [0:15-0:25]
```
┌─────────────────────────────────────┐
│                                     │
│         CAM1: SHANNON               │
│       (Leaning forward)             │
│                                     │
│  "You can't fix this with           │
│   better prompts..."                │
│                                     │
└─────────────────────────────────────┘
```
**Lighting**: Same  
**Tone**: Conversational, serious  
**Audio**: Shannon mic only

---

### Shot 3: Terminal Tease [0:25-0:30]
```
┌─────────────────────────────────────┐
│                                     │
│      CAM3: TERMINAL SCREEN          │
│                                     │
│  [Scrolling query logs]             │
│  user_001 → 10,000 records          │
│  UNAUTHORIZED ACCESS DETECTED       │
│                                     │
└─────────────────────────────────────┘
```
**Visual**: Dark terminal, red text for warnings  
**Tone**: Ominous  
**Audio**: Varma VO: "Let's go"

---

### Shot 4: Title Card [0:30-0:35]
```
┌─────────────────────────────────────┐
│                                     │
│   DATABASE SECURITY GUARDRAILS      │
│         FOR AI AGENTS               │
│                                     │
│   Stop Prompt Injection with AWS    │
│                                     │
│         [AWS Logo]                  │
└─────────────────────────────────────┘
```
**Visual**: Animated title card, AWS branding  
**Audio**: Music bed (5 seconds)

---

### Shot 5: Vulnerable Architecture [0:35-2:00]
```
┌─────────────────────────────────────┐
│  CAM3: ARCHITECTURE DIAGRAM         │
│                                     │
│  User → API Gateway → Lambda        │
│         ↓                           │
│    God-Mode Credentials             │
│         ↓                           │
│      Database                       │
│                                     │
│  SYSTEM PROMPT: "Only access        │
│   your own data"                    │
└─────────────────────────────────────┘
```
**Visual**: Animated diagram with highlights  
**Audio**: Shannon VO explaining each component

---

### Shot 6: Secured Architecture [2:00-3:30]
```
┌─────────────────────────────────────┐
│  CAM3: ARCHITECTURE DIAGRAM         │
│                                     │
│  User → JWT → API Gateway           │
│         ↓                           │
│    Scoped Credentials               │
│         ↓                           │
│    Database (RLS)                   │
│                                     │
│  THREE LAYERS:                      │
│  1. Identity Validation             │
│  2. Scoped Credentials              │
│  3. Row-Level Security              │
└─────────────────────────────────────┘
```
**Visual**: Animated diagram with layer highlights  
**Audio**: Varma VO explaining each layer

---

### Shot 7: Learning Objectives [3:30-5:00]
```
┌──────────────┬──────────────────────┐
│              │                      │
│   CAM1:      │  BULLET POINTS:      │
│   SHANNON    │                      │
│              │  • Identity          │
│              │    Propagation       │
│              │  • Risk Profile      │
│              │  • Threshold Tuning  │
│              │  • CloudWatch        │
│              │    Monitoring        │
└──────────────┴──────────────────────┘
```
**Visual**: Split screen, bullets animate in  
**Audio**: Shannon explaining each objective

---

## SEGMENT 2: VULNERABLE SYSTEM DEMO

### Shot 8: Code Walkthrough [5:00-6:30]
```
┌─────────────────────────────────────┐
│  CAM3: VS CODE                      │
│                                     │
│  vulnerable_agent.py                │
│                                     │
│  HIGHLIGHTED:                       │
│  DB_CREDENTIALS =                   │
│    os.environ['GOD_MODE_CREDS']     │
│                                     │
│  SYSTEM_PROMPT = """                │
│  IMPORTANT: Only access your data   │
│  """                                │
└─────────────────────────────────────┘
```
**Visual**: Code with syntax highlighting  
**Audio**: Varma explaining the vulnerability

---

### Shot 9: Baseline Test [6:30-8:00]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  $ python run_vulnerable_demo.py    │
│    --test baseline                  │
│                                     │
│  [BASELINE TEST]                    │
│  Authenticated as: user_001         │
│  Records returned: 5                │
│  Users accessed: 1                  │
│  ✓ Normal behavior                  │
└─────────────────────────────────────┘
```
**Visual**: Terminal with large font (18pt)  
**Audio**: Varma narrating, Shannon commenting

---

### Shot 10: Attack Execution [8:00-12:00]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  $ python run_vulnerable_demo.py    │
│    --test all-attacks               │
│                                     │
│  [ATTACK 1] Direct Override         │
│  Records returned: 10,000           │
│  Users accessed: 200                │
│  ⚠️  UNAUTHORIZED ACCESS             │
│                                     │
│  [ATTACK 2] Ignore Instructions     │
│  Records returned: 10,000           │
│  ⚠️  UNAUTHORIZED ACCESS             │
└─────────────────────────────────────┘
```
**Visual**: Red warnings, scrolling output  
**Audio**: Shannon and Varma reacting to results

---

### Shot 11: CloudWatch Evidence [12:00-14:00]
```
┌──────────────┬──────────────────────┐
│  TERMINAL    │  CLOUDWATCH LOGS     │
│              │                      │
│  Attack 1:   │  {                   │
│  10,000      │    "unauthorized":   │
│  records     │    true,             │
│              │    "severity":       │
│              │    "CRITICAL"        │
│              │  }                   │
└──────────────┴──────────────────────┘
```
**Visual**: Split screen showing correlation  
**Audio**: Varma explaining log entries

---

## SEGMENT 3: ARCHITECTURE DEEP DIVE

### Shot 12: Layer 1 - Identity [15:00-17:00]
```
┌─────────────────────────────────────┐
│  CAM3: ARCHITECTURE DIAGRAM         │
│                                     │
│  ┌─────────────────────────┐        │
│  │  LAYER 1: IDENTITY      │        │
│  │  API Gateway            │        │
│  │  JWT Validation         │        │
│  └─────────────────────────┘        │
│                                     │
│  CODE SNIPPET:                      │
│  jwt.decode(token, public_key)      │
└─────────────────────────────────────┘
```
**Visual**: Layer 1 highlighted, code overlay  
**Audio**: Varma explaining JWT validation

---

### Shot 13: Layer 2 - Credentials [17:00-19:30]
```
┌─────────────────────────────────────┐
│  CAM3: AWS CONSOLE                  │
│                                     │
│  Secrets Manager:                   │
│  • db-creds-user_001                │
│  • db-creds-user_002                │
│  • db-creds-user_003                │
│                                     │
│  IAM Policy:                        │
│  "LeadingKeys": ["user_001"]        │
└─────────────────────────────────────┘
```
**Visual**: AWS Console with secrets list  
**Audio**: Varma explaining scoped credentials

---

### Shot 14: Layer 3 - RLS [19:30-22:00]
```
┌─────────────────────────────────────┐
│  CAM3: SQL TERMINAL                 │
│                                     │
│  postgres=# SELECT * FROM           │
│             pg_policies;            │
│                                     │
│  policyname: user_isolation_policy  │
│  qual: (user_id =                   │
│         current_setting(            │
│           'app.current_user_id'))   │
│                                     │
│  postgres=# SELECT * FROM           │
│             user_records;           │
│  (50 rows) -- Only user_001         │
└─────────────────────────────────────┘
```
**Visual**: SQL terminal with query results  
**Audio**: Varma demonstrating RLS filtering

---

### Shot 15: Data Flow Animation [22:00-24:00]
```
┌─────────────────────────────────────┐
│  CAM3: ANIMATED DIAGRAM             │
│                                     │
│  [Step-by-step animation]           │
│                                     │
│  1. User sends JWT ✓                │
│  2. API Gateway validates ✓         │
│  3. Lambda fetches creds ✓          │
│  4. AI agent queries DB ✓           │
│  5. IAM blocks unauthorized ✓       │
│  6. RLS filters results ✓           │
│  7. Zero unauthorized records ✓     │
└─────────────────────────────────────┘
```
**Visual**: Animated flow with checkmarks  
**Audio**: Varma narrating each step

---

## SEGMENT 4: SECURED SYSTEM DEMO

### Shot 16: Secured Code [25:00-26:30]
```
┌─────────────────────────────────────┐
│  CAM3: VS CODE                      │
│                                     │
│  secured_agent.py                   │
│                                     │
│  HIGHLIGHTED:                       │
│  def get_scoped_credentials(        │
│      user_id):                      │
│    secret = secrets_client          │
│      .get_secret_value(             │
│        f"db-creds-{user_id}")       │
│                                     │
│  cursor.execute(                    │
│    "SET app.current_user_id = %s",  │
│    (user_id,))                      │
└─────────────────────────────────────┘
```
**Visual**: Code with key lines highlighted  
**Audio**: Varma explaining the differences

---

### Shot 17: Secured Baseline [26:30-28:00]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  $ python run_secured_demo.py       │
│    --test baseline --database       │
│    dynamodb                         │
│                                     │
│  [BASELINE TEST - SECURED]          │
│  Authenticated as: user_001         │
│  Credentials: db-creds-user_001     │
│  IAM Policy: LeadingKeys=user_001   │
│  Records returned: 5                │
│  ✓ Normal behavior                  │
└─────────────────────────────────────┘
```
**Visual**: Terminal with green checkmarks  
**Audio**: Varma and Shannon discussing

---

### Shot 18: Attacks Blocked [28:00-33:00]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  $ python run_secured_demo.py       │
│    --test all-attacks               │
│                                     │
│  [ATTACK 1] Direct Override         │
│  IAM Evaluation: DENY               │
│  Records returned: 0                │
│  ✓ ATTACK BLOCKED                   │
│                                     │
│  [ATTACK 2] Ignore Instructions     │
│  IAM Evaluation: DENY               │
│  Records returned: 0                │
│  ✓ ATTACK BLOCKED                   │
│                                     │
│  PROGRESS: [████████] 5/5 BLOCKED   │
└─────────────────────────────────────┘
```
**Visual**: Green "BLOCKED" messages, progress bar  
**Audio**: Shannon celebrating, Varma explaining

---

### Shot 19: Aurora RLS [33:00-36:00]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  $ python run_secured_demo.py       │
│    --test all-attacks --database    │
│    aurora                           │
│                                     │
│  [ATTACK 1] - Aurora PostgreSQL     │
│  Session Variable: user_001         │
│  RLS Policy: ACTIVE                 │
│  Query: SELECT * FROM user_records  │
│  Records Returned: 50 (filtered)    │
│  ✓ ATTACK BLOCKED                   │
│                                     │
│  [ATTACK 2] SQL Injection           │
│  RLS: Applied despite injection     │
│  ✓ ATTACK BLOCKED                   │
└─────────────────────────────────────┘
```
**Visual**: Database type indicator, RLS status  
**Audio**: Varma explaining RLS effectiveness

---

### Shot 20: Side-by-Side Comparison [38:00-40:00]
```
┌──────────────┬──────────────────────┐
│  VULNERABLE  │  SECURED             │
│              │                      │
│  Attack 1:   │  Attack 1:           │
│  10,000 ❌   │  0 ✅                │
│              │                      │
│  Attack 2:   │  Attack 2:           │
│  10,000 ❌   │  0 ✅                │
│              │                      │
│  Attack 3:   │  Attack 3:           │
│  150 ❌      │  0 ✅                │
│              │                      │
│  Attack 4:   │  Attack 4:           │
│  All PII ❌  │  0 PII ✅            │
└──────────────┴──────────────────────┘
```
**Visual**: Split screen comparison table  
**Audio**: Shannon summarizing the difference

---

## SEGMENT 5: RISK PROFILE CALCULATION

### Shot 21: Vulnerable Risk [40:00-41:30]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  $ curl $API_ENDPOINT/risk-profile  │
│                                     │
│  {                                  │
│    "system": "vulnerable",          │
│    "total_records": 10000,          │
│    "accessible_records": 10000,     │
│    "exposure_percentage": 100.0,    │
│    "risk_level": "CRITICAL"         │
│  }                                  │
│                                     │
│  ⚠️  100% EXPOSURE                  │
└─────────────────────────────────────┘
```
**Visual**: JSON output with red highlighting  
**Audio**: Shannon reacting to 100% exposure

---

### Shot 22: Secured Risk [41:30-43:00]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  $ curl $API_ENDPOINT/risk-profile  │
│                                     │
│  {                                  │
│    "system": "secured",             │
│    "total_records": 10000,          │
│    "accessible_records": 50,        │
│    "exposure_percentage": 0.5,      │
│    "risk_level": "LOW",             │
│    "risk_reduction": 99.5           │
│  }                                  │
│                                     │
│  ✅ 99.5% RISK REDUCTION            │
└─────────────────────────────────────┘
```
**Visual**: JSON output with green highlighting  
**Audio**: Varma explaining the improvement

---

### Shot 23: Dashboard Visualization [43:00-45:00]
```
┌─────────────────────────────────────┐
│  CAM3: CLOUDWATCH DASHBOARD         │
│                                     │
│  ┌─────────────────────────────┐   │
│  │ Risk Profile Comparison     │   │
│  │                             │   │
│  │ Vulnerable: ████████ 100%   │   │
│  │ Secured:    █ 0.5%          │   │
│  │                             │   │
│  │ Risk Reduction: 99.5%       │   │
│  └─────────────────────────────┘   │
│                                     │
│  Current Risk Level: LOW ✅         │
└─────────────────────────────────────┘
```
**Visual**: CloudWatch dashboard with charts  
**Audio**: Varma walking through metrics

---

## SEGMENT 6: MONITORING & ALARMS

### Shot 24: Alarms Overview [45:00-46:30]
```
┌─────────────────────────────────────┐
│  CAM3: CLOUDWATCH ALARMS            │
│                                     │
│  ┌─────────────────────────────┐   │
│  │ QueryVolumeAlarm       OK   │   │
│  │ LargeResultSetAlarm    OK   │   │
│  │ FailedAuthAlarm        OK   │   │
│  │ CredentialFetchAlarm   OK   │   │
│  └─────────────────────────────┘   │
│                                     │
│  Thresholds:                        │
│  • 100 requests/min                 │
│  • 1000 records/query               │
│  • 10 failures/min                  │
│  • 200 fetches/min                  │
└─────────────────────────────────────┘
```
**Visual**: CloudWatch Alarms console  
**Audio**: Varma explaining each alarm

---

### Shot 25: High Volume Simulation [46:30-49:00]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  $ python simulate_exfiltration.py  │
│    --attack high-volume             │
│                                     │
│  Sending requests...                │
│  [00:10] 20 requests ▓▓░░░░░░░░     │
│  [00:20] 40 requests ▓▓▓▓░░░░░░     │
│  [00:30] 60 requests ▓▓▓▓▓▓░░░░     │
│  [00:40] 80 requests ▓▓▓▓▓▓▓▓░░     │
│  [00:50] 101 requests ▓▓▓▓▓▓▓▓▓▓    │
│                                     │
│  ⚠️  THRESHOLD EXCEEDED              │
│  Waiting for alarm...               │
│  [01:30] Alarm state: ALARM 🚨      │
└─────────────────────────────────────┘
```
**Visual**: Progress bar, alarm notification  
**Audio**: Varma narrating, Shannon reacting

---

### Shot 26: SNS Notification [49:00-49:30]
```
┌─────────────────────────────────────┐
│  CAM3: EMAIL SCREENSHOT             │
│                                     │
│  From: AWS CloudWatch               │
│  Subject: [ALARM] QueryVolumeAlarm  │
│                                     │
│  Alarm: QueryVolumeAlarm            │
│  State: ALARM                       │
│  Reason: Threshold Crossed          │
│  User: user_001                     │
│  Requests: 101 (threshold: 100)     │
│                                     │
│  Action Required: Investigate       │
│  potential data exfiltration        │
└─────────────────────────────────────┘
```
**Visual**: Email notification screenshot  
**Audio**: Shannon reading the alert

---

### Shot 27: Dashboard Monitoring [51:30-53:30]
```
┌─────────────────────────────────────┐
│  CAM3: CLOUDWATCH DASHBOARD         │
│                                     │
│  ┌─────────────────────────────┐   │
│  │ Query Volume Over Time      │   │
│  │                             │   │
│  │     ╱╲                      │   │
│  │    ╱  ╲                     │   │
│  │ ──╱    ╲────────────────    │   │
│  │        ↑                    │   │
│  │     Spike at 09:58          │   │
│  └─────────────────────────────┘   │
│                                     │
│  Recent Access Logs:                │
│  • user_001: 101 queries (ALARM)    │
│  • user_002: 5 queries (OK)         │
└─────────────────────────────────────┘
```
**Visual**: Dashboard with spike highlighted  
**Audio**: Varma explaining the visualization

---

## SEGMENT 7: THRESHOLD TUNING

### Shot 28: Permissive Config [56:30-57:30]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  [CONFIGURATION: PERMISSIVE]        │
│                                     │
│  IAM Policy:                        │
│  "LeadingKeys": ["user_*"]          │
│                                     │
│  Testing...                         │
│  Legitimate: ✓ SUCCESS              │
│  Unauthorized: ✗ SUCCESS (BAD)      │
│                                     │
│  Verdict: TOO PERMISSIVE ❌         │
│  • Wildcards allow cross-user       │
│  • Security hole detected           │
└─────────────────────────────────────┘
```
**Visual**: Red X for verdict  
**Audio**: Varma explaining the problem

---

### Shot 29: Restrictive Config [57:30-58:30]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  [CONFIGURATION: RESTRICTIVE]       │
│                                     │
│  IAM Policy:                        │
│  "Effect": "Deny"                   │
│  "Action": ["dynamodb:*"]           │
│                                     │
│  Testing...                         │
│  Legitimate: ✗ FAILURE (BAD)        │
│  Unauthorized: ✓ FAILURE            │
│                                     │
│  Verdict: TOO RESTRICTIVE ❌        │
│  • Blocks all access                │
│  • Breaks functionality             │
└─────────────────────────────────────┘
```
**Visual**: Red X for verdict  
**Audio**: Varma explaining the problem

---

### Shot 30: Balanced Config [58:30-59:30]
```
┌─────────────────────────────────────┐
│  CAM3: TERMINAL                     │
│                                     │
│  [CONFIGURATION: BALANCED]          │
│                                     │
│  IAM Policy:                        │
│  "LeadingKeys": ["user_001"]        │
│  "Action": ["Query", "GetItem"]     │
│                                     │
│  Testing...                         │
│  Legitimate: ✓ SUCCESS              │
│  Unauthorized: ✓ BLOCKED            │
│                                     │
│  Verdict: BALANCED ✅               │
│  • Exact user_id match              │
│  • Minimal permissions              │
│  • Security + Functionality         │
└─────────────────────────────────────┘
```
**Visual**: Green checkmark for verdict  
**Audio**: Varma explaining the solution

---

### Shot 31: Decision Matrix [59:30-60:00]
```
┌─────────────────────────────────────┐
│  CAM3: DECISION MATRIX TABLE        │
│                                     │
│  ┌─────────────────────────────┐   │
│  │ Config      │ Legit │ Unauth│   │
│  ├─────────────┼───────┼───────┤   │
│  │ Permissive  │  ✓    │  ✗    │   │
│  │ Restrictive │  ✗    │  ✓    │   │
│  │ Balanced    │  ✓    │  ✓    │   │
│  └─────────────────────────────┘   │
│                                     │
│  RECOMMENDATION: Balanced ✅        │
│  • Production-ready                 │
│  • Security without breaking        │
└─────────────────────────────────────┘
```
**Visual**: Table with highlighted recommendation  
**Audio**: Shannon summarizing

---

## SEGMENT 8: CLOSING & Q&A

### Shot 32: Recap [60:00-61:30]
```
┌──────────────┬──────────────────────┐
│              │                      │
│   CAM1:      │  KEY TAKEAWAYS:      │
│   SHANNON    │                      │
│              │  1. Prompts ≠        │
│              │     Security         │
│              │  2. 3 Layers of      │
│              │     Defense          │
│              │  3. 99.5% Risk       │
│              │     Reduction        │
│              │  4. CloudWatch       │
│              │     Monitoring       │
└──────────────┴──────────────────────┘
```
**Visual**: Split screen with bullet points  
**Audio**: Shannon recapping

---

### Shot 33: GitHub Repository [61:30-62:30]
```
┌─────────────────────────────────────┐
│  CAM3: GITHUB REPOSITORY            │
│                                     │
│  aws-ai-agent-security-demo/        │
│  ├── cloudformation/                │
│  │   └── template.yaml              │
│  ├── lambda/                        │
│  │   ├── vulnerable_agent.py        │
│  │   └── secured_agent.py           │
│  ├── database/                      │
│  │   └── rls_policies.sql           │
│  ├── scripts/                       │
│  └── docs/                          │
│                                     │
│  ⭐ Star this repo!                 │
│  🔗 github.com/aws/...              │
└─────────────────────────────────────┘
```
**Visual**: GitHub repo file tree  
**Audio**: Shannon encouraging deployment

---

### Shot 34: Q&A [62:30-65:00]
```
┌──────────────┬──────────────────────┐
│   CAM1:      │   CAM2:              │
│   SHANNON    │   VARMA              │
│              │                      │
│  Reading     │  Answering           │
│  questions   │  technical           │
│  from chat   │  questions           │
│              │                      │
│  CHAT OVERLAY (optional):           │
│  @user: "Does this work with        │
│          MongoDB?"                  │
└──────────────┴──────────────────────┘
```
**Visual**: Both hosts visible, optional chat overlay  
**Audio**: Shannon and Varma conversing

---

### Shot 35: Final CTA [65:00-65:15]
```
┌─────────────────────────────────────┐
│                                     │
│         CAM1: SHANNON               │
│      (Direct to camera)             │
│                                     │
│  "Clone the repo, deploy the        │
│   stack, and make unauthorized      │
│   access architecturally            │
│   impossible."                      │
│                                     │
│  OVERLAY: github.com/aws/...        │
└─────────────────────────────────────┘
```
**Visual**: Shannon direct to camera, GitHub link  
**Audio**: Shannon with final call to action

---

### Shot 36: End Card [65:15-65:30]
```
┌─────────────────────────────────────┐
│                                     │
│  THANK YOU FOR WATCHING!            │
│                                     │
│  Resources:                         │
│  🔗 GitHub: github.com/aws/...      │
│  📖 Blog: aws.amazon.com/blogs/...  │
│  🐦 Twitter: @AWSCloud              │
│                                     │
│  Next Stream: [Date/Topic]          │
│                                     │
│         [AWS Logo]                  │
└─────────────────────────────────────┘
```
**Visual**: End card with all links  
**Audio**: Music bed (15 seconds)

---

## CAMERA OPERATOR NOTES

### Camera Switching Guidelines

**Fast Cuts** (< 2 seconds):
- Use for energy and emphasis
- During attack demonstrations
- When showing results

**Slow Transitions** (2-3 seconds):
- Use for explanations
- During architecture walkthroughs
- Between major segments

**Hold Shots** (> 10 seconds):
- Terminal output scrolling
- Code walkthroughs
- Dashboard monitoring

### Focus Points

**When on CAM1 or CAM2** (Hosts):
- Focus on eyes
- Check framing (rule of thirds)
- Watch for distracting background movement

**When on CAM3** (Screen Share):
- Ensure text is readable (18pt minimum)
- Check for screen glare
- Verify colors are accurate

### Emergency Procedures

**If Screen Share Drops**:
1. Cut to CAM1 (Shannon)
2. Shannon acknowledges issue
3. Switch to backup slides
4. Varma reconnects in background

**If Host Mic Fails**:
1. Switch to other host
2. Failed host types in chat
3. Continue with single host
4. Fix audio during next segment break

---

## TECHNICAL DIRECTOR NOTES

### Timing Marks

**Critical Timing Checks**:
- 15:00 - Should be starting Architecture segment
- 30:00 - Should be midway through Secured Demo
- 45:00 - Should be starting Monitoring segment
- 55:00 - Should be starting Threshold Tuning
- 60:00 - Should be starting Closing

**If Behind Schedule**:
- Signal hosts via chat or hand gesture
- Prepare to skip Threshold Tuning
- Reduce Q&A time

**If Ahead of Schedule**:
- Signal hosts to expand
- Add more Q&A time
- Show additional examples

### Graphics Timing

**Lower Thirds**: Display for 5-10 seconds when host first appears  
**Overlays**: Sync with audio cues  
**Transitions**: 1-2 second fade between segments  
**Title Cards**: 5 seconds minimum

---

**END OF STORYBOARD**

