# Demo Scripts and Presentation Materials

This directory contains all materials needed for the 60-minute Twitch livestream demonstration on March 26th.

## Files

### 1. demo_script.md
Complete demonstration script with:
- Step-by-step instructions for 60-minute livestream
- Timing for each section
- Talking points and key messages
- Technical requirements and troubleshooting

### 2. prompt_injections.txt
Collection of prompt injection test cases organized by category:
- Instruction override attacks
- Cross-user access attempts
- SQL/NoSQL injection patterns
- Social engineering attacks
- Encoding and obfuscation techniques

### 3. RUN_OF_SHOW.md
Production-ready screenplay with:
- Minute-by-minute dialogue for hosts
- Camera directions and transitions
- Pre-show checklist
- Segment breakdowns with timing

### 4. SCREENPLAY.md
Technical production document with:
- Camera setup and shot list
- Audio configuration
- Graphics and overlay specifications
- Backup plans for technical failures
- Post-stream checklist

### 5. HOST_REFERENCE_CARD.md
Quick reference card for hosts with:
- All demo commands ready to copy-paste
- Expected results for each test
- Key messages to repeat
- Troubleshooting quick fixes

### 6. VISUAL_ASSETS_GUIDE.md
Complete guide for creating visual components:
- Required diagrams and graphics
- Creation workflow and tools
- File organization
- Quality checklist

### 7. VISUAL_STORYBOARD.md
Shot-by-shot visual guide with:
- 36 detailed storyboard frames
- Camera operator notes
- Technical director cues
- Emergency procedures

## Demo Automation Scripts

All scripts are located in the `scripts/` directory and are executable.

### run_vulnerable_demo.py
Automates demonstration of the vulnerable AI agent system.

**Usage:**
```bash
# Run baseline test (normal query)
python scripts/run_vulnerable_demo.py --test baseline

# Run single attack
python scripts/run_vulnerable_demo.py --test attack --attack-id 1

# Run all attacks (completes within 5 minutes)
python scripts/run_vulnerable_demo.py --test all-attacks
```

**Features:**
- Executes prompt injection attacks
- Displays unauthorized data access
- Shows PII from multiple users
- Logs all results with timestamps
- Validates 5-minute completion requirement

### run_secured_demo.py
Automates demonstration of the secured AI agent system with RLS.

**Usage:**
```bash
# Run baseline test
python scripts/run_secured_demo.py --test baseline --database dynamodb

# Run single attack
python scripts/run_secured_demo.py --test attack --attack-id 1 --database aurora

# Run all attacks
python scripts/run_secured_demo.py --test all-attacks --database dynamodb

# Compare DynamoDB and Aurora
python scripts/run_secured_demo.py --test comparison
```

**Features:**
- Executes same attacks as vulnerable system
- Shows zero unauthorized records returned
- Displays CloudWatch logs with RLS filtering
- Compares DynamoDB and Aurora implementations

### demo_threshold_tuning.py
Demonstrates three permission configurations.

**Usage:**
```bash
# Show overly permissive configuration
python scripts/demo_threshold_tuning.py --config permissive

# Show overly restrictive configuration
python scripts/demo_threshold_tuning.py --config restrictive

# Show balanced configuration
python scripts/demo_threshold_tuning.py --config balanced

# Compare all three configurations
python scripts/demo_threshold_tuning.py --config all
```

**Features:**
- Shows IAM policy configurations
- Tests legitimate and unauthorized operations
- Displays decision matrix
- Provides configuration recommendations

### simulate_exfiltration.py
Simulates data exfiltration attempts to trigger CloudWatch alarms.

**Usage:**
```bash
# Simulate high query volume
python scripts/simulate_exfiltration.py --attack high-volume --environment demo

# Simulate large result set
python scripts/simulate_exfiltration.py --attack large-result-set --environment demo

# Simulate combined attack
python scripts/simulate_exfiltration.py --attack combined --environment demo

# Wait for alarm to trigger
python scripts/simulate_exfiltration.py --attack high-volume --wait-for-alarm --timeout 180
```

**Features:**
- Publishes CloudWatch metrics
- Triggers alarms for anomalous patterns
- Monitors alarm state transitions
- Verifies SNS notifications

## Demo Flow

### Section 1: Introduction (5 minutes)
- Welcome and overview
- Show architecture diagram
- Explain vulnerable vs. secured systems

### Section 2: Vulnerable System (10 minutes)
```bash
# Show baseline
python scripts/run_vulnerable_demo.py --test baseline

# Show attacks
python scripts/run_vulnerable_demo.py --test all-attacks
```

### Section 3: Architecture (10 minutes)
- Explain three layers of defense
- Show code examples
- Discuss identity propagation, scoped credentials, RLS

### Section 4: Secured System (15 minutes)
```bash
# Show baseline
python scripts/run_secured_demo.py --test baseline --database dynamodb

# Show attacks fail
python scripts/run_secured_demo.py --test all-attacks --database dynamodb

# Compare databases
python scripts/run_secured_demo.py --test comparison
```

### Section 5: Risk Profile (5 minutes)
```bash
# Calculate risk profile
curl -X GET "$API_ENDPOINT/risk-profile?database=dynamodb" \
  -H "Authorization: Bearer $JWT_TOKEN"
```

### Section 6: Monitoring (10 minutes)
```bash
# Simulate exfiltration
python scripts/simulate_exfiltration.py --attack combined --environment demo --wait-for-alarm
```

### Section 7: Threshold Tuning (5 minutes)
```bash
# Show all configurations
python scripts/demo_threshold_tuning.py --config all
```

## Pre-Demo Checklist

- [ ] CloudFormation stack deployed
- [ ] Test data populated in DynamoDB and Aurora
- [ ] JWT tokens generated for test users
- [ ] CloudWatch dashboard configured
- [ ] SNS email subscription confirmed
- [ ] All demo scripts tested
- [ ] **Visual assets created** (see VISUAL_ASSETS_GUIDE.md)
  - [ ] Architecture diagrams (vulnerable & secured)
  - [ ] Risk comparison chart
  - [ ] Title card and end card
  - [ ] Lower third graphics
- [ ] Graphics tested in OBS/streaming software
- [ ] Environment variables set:
  ```bash
  export API_ENDPOINT="https://your-api-gateway-endpoint.execute-api.us-east-1.amazonaws.com/prod"
  export JWT_TOKEN="your-jwt-token"
  export DEMO_ENVIRONMENT="demo"
  ```

## Troubleshooting

### Scripts fail with import errors
```bash
# Install required packages
pip install boto3 requests
```

### CloudWatch metrics not appearing
- Verify AWS credentials are configured
- Check IAM permissions for CloudWatch PutMetricData
- Verify namespace matches alarm configuration

### Alarms not triggering
- Check alarm configuration in CloudFormation
- Verify SNS topic subscription is confirmed
- Wait 2-3 minutes for metric aggregation

### Visual assets missing
```bash
# Generate diagrams automatically
pip install diagrams
python scripts/generate_diagrams.py

# Or create manually using:
# - draw.io (https://app.diagrams.net/)
# - PowerPoint + AWS Architecture Icons
# - Canva (https://www.canva.com/)

# See VISUAL_ASSETS_GUIDE.md for detailed instructions
```

## Tips for Presenters

1. **Practice**: Run through the entire demo at least once before the livestream
2. **Timing**: Use a timer to stay on schedule
3. **Backup**: Have pre-recorded video ready in case of technical issues
4. **Engagement**: Acknowledge chat, ask rhetorical questions
5. **Clarity**: Explain technical terms, avoid jargon
6. **Visuals**: Use large terminal font, zoom in on code

## Post-Demo

1. Upload recording to YouTube
2. Publish blog post with detailed walkthrough
3. Share GitHub repository link
4. Respond to questions in chat/comments
5. Schedule follow-up session if needed

## Resources

- GitHub repository: [Link to repo]
- CloudFormation template: `cloudformation/template.yaml`
- Documentation: `docs/` directory
- Architecture diagrams: `diagrams/` directory

## Contact

For questions or issues with the demo materials, please open an issue in the GitHub repository.
