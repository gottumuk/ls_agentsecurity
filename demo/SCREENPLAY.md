# SCREENPLAY: Database Security Guardrails for AI Agents

**Production Document for Technical Director and Streaming Team**

---

## PRODUCTION OVERVIEW

**Format**: Live technical demonstration with two hosts  
**Duration**: 60 minutes (65 minutes with Q&A buffer)  
**Platforms**: AWS Twitch (primary), AWS YouTube, AWS D&A LinkedIn  
**Recording**: Yes, for post-stream upload and editing

---

## CAST & CREW

**On-Camera Talent**:
- **Shannon Brazil** - Host/Moderator (primary camera)
- **Varma Gottumukkala** - Technical Expert (secondary camera, screen share)

**Production Team**:
- **Technical Director** - Manages camera switching, overlays, transitions
- **Audio Engineer** - Monitors levels, manages mics
- **Chat Moderator** - Monitors chat, flags questions for hosts
- **Backup Operator** - Ready to switch to backup content if technical issues

---

## CAMERA SETUP

### Camera 1 (Shannon - Host)
- **Position**: Center frame, medium shot
- **Background**: AWS branded backdrop or clean office
- **Lighting**: Key light + fill light, no harsh shadows
- **Use**: Introduction, transitions, Q&A

### Camera 2 (Varma - Technical Expert)
- **Position**: Center frame, medium shot
- **Background**: Technical setup visible (monitors, equipment)
- **Lighting**: Key light + fill light
- **Use**: Technical explanations, code walkthroughs

### Camera 3 (Screen Share)
- **Source**: Varma's workstation
- **Resolution**: 1920x1080 minimum
- **Content**: Terminal, VS Code, AWS Console, CloudWatch
- **Use**: All demonstrations and code reviews

### Camera 4 (Split Screen)
- **Layout**: Shannon (left 1/3) + Screen share (right 2/3)
- **Use**: Host commentary during technical demonstrations

---

## AUDIO SETUP

### Shannon (Host)
- **Mic**: Lavalier or headset mic
- **Level**: -12dB to -6dB (speaking voice)
- **Processing**: Light compression, noise gate

### Varma (Technical Expert)
- **Mic**: Lavalier or headset mic
- **Level**: -12dB to -6dB (speaking voice)
- **Processing**: Light compression, noise gate

### System Audio (Demos)
- **Source**: Varma's workstation
- **Level**: -20dB to -15dB (background, not competing with voice)
- **Use**: Terminal beeps, notification sounds (optional)

---

## GRAPHICS & OVERLAYS

### Lower Thirds
- **Shannon Brazil** - Host, AWS
- **Varma Gottumukkala** - Technical Expert, AWS

### Title Cards
- Stream title + AWS logo (opening)
- Section titles (transitions between segments)
- Key takeaways (closing)

### On-Screen Text
- GitHub repository URL (persistent in corner)
- Command snippets (when typing in terminal)
- Key metrics (during risk profile calculation)
- Alarm thresholds (during monitoring demo)

### Diagrams
- Architecture diagram (vulnerable system)
- Architecture diagram (secured system)
- Data flow animation
- Incident response workflow

---

## DETAILED SHOT LIST

### SEGMENT 1: COLD OPEN (0:00-5:00)

| Time | Shot | Audio | Graphics | Notes |
|------|------|-------|----------|-------|
| 0:00 | CAM 1 (Shannon) | Shannon: Cold open hook | Lower third | Direct to camera, urgent tone |
| 0:15 | CAM 1 (Shannon) | Shannon: Problem statement | None | Lean in, conversational |
| 0:25 | CAM 3 (Screen) | Varma: "Let's go" | None | Terminal with scrolling logs |
| 0:30 | TITLE CARD | Music bed | Stream title + AWS logo | 5-second animation |
| 0:35 | CAM 3 (Screen) | Shannon VO: Diagram explanation | Architecture diagram overlay | Vulnerable system diagram |
| 2:00 | CAM 3 (Screen) | Varma VO: Solution preview | Architecture diagram overlay | Secured system diagram |
| 3:30 | CAM 4 (Split) | Shannon: Learning objectives | Bullet points overlay | Shannon left, bullets right |
| 4:45 | CAM 3 (Screen) | Transition to demo | None | Terminal ready for commands |

**Technical Notes**:
- Pre-load architecture diagrams for quick switching
- Have terminal window ready with large font (18pt+)
- Test screen share quality before going live

---

### SEGMENT 2: VULNERABLE SYSTEM DEMO (5:00-15:00)

| Time | Shot | Audio | Graphics | Notes |
|------|------|-------|----------|-------|
| 5:00 | CAM 3 (Screen) | Varma: Code walkthrough | Code highlights | VS Code with vulnerable_agent.py |
| 6:30 | CAM 3 (Screen) | Varma: Baseline test | Command overlay | Terminal, large font |
| 8:00 | CAM 3 (Screen) | Shannon VO: Attack intro | None | Terminal ready for attacks |
| 8:15 | CAM 3 (Screen) | Varma: Running attacks | Attack counter overlay | Show progress: 1/5, 2/5, etc. |
| 12:00 | CAM 3 (Screen) | Varma: CloudWatch logs | Split screen: Terminal + CloudWatch | Show correlation |
| 14:00 | CAM 1 (Shannon) | Shannon: Transition | None | Camera on host |

**Technical Notes**:
- Pre-test all demo scripts to ensure they complete in time
- Have CloudWatch console open in separate browser tab
- Prepare to switch between terminal and CloudWatch quickly
- If demo fails, switch to backup video (pre-recorded)

---

### SEGMENT 3: ARCHITECTURE DEEP DIVE (15:00-25:00)

| Time | Shot | Audio | Graphics | Notes |
|------|------|-------|----------|-------|
| 15:00 | CAM 3 (Screen) | Varma: Layer 1 explanation | Architecture diagram with Layer 1 highlighted | Animated highlights |
| 17:00 | CAM 3 (Screen) | Varma: Layer 2 explanation | Architecture diagram with Layer 2 highlighted | Show Secrets Manager |
| 19:30 | CAM 3 (Screen) | Varma: Layer 3 explanation | Architecture diagram with Layer 3 highlighted | Show RLS policy |
| 22:00 | CAM 3 (Screen) | Varma: Data flow walkthrough | Animated data flow diagram | Step-by-step animation |
| 24:00 | CAM 4 (Split) | Shannon + Varma: Transition | None | Both hosts visible |

**Technical Notes**:
- Pre-load all architecture diagrams
- Test animation timing (should match narration)
- Have AWS Console tabs ready: IAM, Secrets Manager, RDS
- Prepare SQL terminal connection to Aurora

---

### SEGMENT 4: SECURED SYSTEM DEMO (25:00-40:00)

| Time | Shot | Audio | Graphics | Notes |
|------|------|-------|----------|-------|
| 25:00 | CAM 3 (Screen) | Varma: Code walkthrough | Code highlights | VS Code with secured_agent.py |
| 26:30 | CAM 3 (Screen) | Varma: Baseline test | Command overlay | Terminal |
| 28:00 | CAM 3 (Screen) | Shannon VO: Attack intro | None | Terminal ready |
| 28:15 | CAM 3 (Screen) | Varma: Running attacks | Attack counter + results overlay | Show "BLOCKED" status |
| 33:00 | CAM 3 (Screen) | Varma: Aurora comparison | Database type indicator | Show "Aurora PostgreSQL" |
| 36:00 | CAM 3 (Screen) | Varma: CloudWatch logs | Split screen: Terminal + CloudWatch | Compare to vulnerable logs |
| 38:00 | CAM 3 (Screen) | Varma: Side-by-side comparison | Comparison table overlay | Vulnerable vs. Secured |

**Technical Notes**:
- Pre-test secured demo scripts
- Have comparison table graphic ready
- Prepare CloudWatch logs for both systems
- Test database switching (DynamoDB to Aurora)

---

### SEGMENT 5: RISK PROFILE (40:00-45:00)

| Time | Shot | Audio | Graphics | Notes |
|------|------|-------|----------|-------|
| 40:00 | CAM 3 (Screen) | Varma: Vulnerable risk profile | JSON output highlighted | Terminal with curl command |
| 41:30 | CAM 3 (Screen) | Varma: Secured risk profile | JSON output highlighted | Terminal with curl command |
| 43:00 | CAM 3 (Screen) | Varma: Dashboard visualization | None | CloudWatch dashboard |
| 44:30 | CAM 4 (Split) | Shannon + Varma: Transition | None | Both hosts visible |

**Technical Notes**:
- Pre-format JSON output for readability (use jq)
- Have CloudWatch dashboard open and configured
- Prepare to highlight key metrics (99.5% reduction)

---

### SEGMENT 6: MONITORING & ALARMS (45:00-55:00)

| Time | Shot | Audio | Graphics | Notes |
|------|------|-------|----------|-------|
| 45:00 | CAM 3 (Screen) | Varma: Alarms overview | Alarm list overlay | CloudWatch Alarms console |
| 46:30 | CAM 3 (Screen) | Varma: High volume simulation | Progress indicator | Terminal with simulation script |
| 49:00 | CAM 3 (Screen) | Varma: Large result set simulation | Progress indicator | Terminal |
| 51:30 | CAM 3 (Screen) | Varma: Dashboard walkthrough | Widget highlights | CloudWatch dashboard |
| 53:30 | CAM 3 (Screen) | Varma: Response workflow | Workflow diagram overlay | Incident response diagram |

**Technical Notes**:
- Simulations take 90-120 seconds; plan for wait time
- Have SNS email ready to show (pre-captured screenshot if needed)
- Monitor alarm state in real-time
- Prepare incident response diagram

---

### SEGMENT 7: THRESHOLD TUNING (55:00-60:00)

| Time | Shot | Audio | Graphics | Notes |
|------|------|-------|----------|-------|
| 55:00 | CAM 4 (Split) | Shannon + Varma: Intro | None | Both hosts visible |
| 56:30 | CAM 3 (Screen) | Varma: Permissive config | Config comparison overlay | Terminal with tuning script |
| 57:30 | CAM 3 (Screen) | Varma: Restrictive config | Config comparison overlay | Terminal |
| 58:30 | CAM 3 (Screen) | Varma: Balanced config | Config comparison overlay | Terminal |
| 59:30 | CAM 3 (Screen) | Varma: Decision matrix | Decision matrix table | Full-screen table |

**Technical Notes**:
- Pre-test tuning scripts for timing
- Have decision matrix graphic ready
- Prepare to highlight "Balanced" as recommended

---

### SEGMENT 8: CLOSING & Q&A (60:00-65:00)

| Time | Shot | Audio | Graphics | Notes |
|------|------|-------|----------|-------|
| 60:00 | CAM 4 (Split) | Shannon: Recap | Key takeaways overlay | Bullet points appear |
| 61:30 | CAM 3 (Screen) | Shannon: Resources | GitHub repo on screen | Scroll through repo |
| 62:30 | CAM 4 (Split) | Shannon + Varma: Q&A | Chat overlay (optional) | Read questions from chat |
| 65:00 | CAM 1 (Shannon) | Shannon: Final CTA | GitHub link overlay | Direct to camera |
| 65:15 | END CARD | Music bed | End card with links | 15-second hold |

**Technical Notes**:
- Have GitHub repo open and ready to share
- Monitor chat for good questions during stream
- Prepare end card with all relevant links
- Keep stream running for 30 seconds after end card for platform processing

---

## BACKUP PLANS

### Technical Failure Scenarios

**Scenario 1: Demo Script Fails**
- **Action**: Switch to pre-recorded video of successful demo
- **Duration**: 2-3 minutes per segment
- **Location**: Local drive + cloud backup
- **Transition**: "Let me show you a recording of this working..."

**Scenario 2: Screen Share Drops**
- **Action**: Switch to camera on hosts, use backup slides
- **Duration**: Remainder of segment
- **Location**: Slides loaded in presentation software
- **Transition**: "While we troubleshoot, let me walk you through the architecture..."

**Scenario 3: AWS Service Outage**
- **Action**: Switch to architecture discussion + pre-recorded demos
- **Duration**: Remainder of stream
- **Location**: Backup video files + slides
- **Transition**: "We're experiencing some AWS connectivity issues, so let's dive deeper into the architecture..."

**Scenario 4: Host Audio Failure**
- **Action**: Remaining host continues solo, failed host types in chat
- **Duration**: Remainder of stream
- **Transition**: "Varma's having audio issues, but he'll answer questions in chat..."

**Scenario 5: Complete Technical Failure**
- **Action**: Switch to full pre-recorded presentation
- **Duration**: 60 minutes
- **Location**: Backup video file
- **Transition**: "We're experiencing technical difficulties. Here's our pre-recorded presentation..."

---

## TIMING CONTINGENCIES

### Running Ahead of Schedule (>5 minutes early)

**Options**:
1. Expand Q&A section
2. Deep dive into IAM policy conditions
3. Show CloudFormation template structure
4. Demonstrate credential rotation
5. Discuss cost optimization strategies

### Running Behind Schedule (>5 minutes late)

**Options to Cut**:
1. Skip threshold tuning demonstration (save 5 minutes)
2. Reduce Q&A time (save 2-3 minutes)
3. Combine DynamoDB and Aurora demos (save 3 minutes)
4. Shorten architecture deep dive (save 2-3 minutes)

**Priority Order** (what to keep):
1. Vulnerable system demo (MUST SHOW)
2. Secured system demo (MUST SHOW)
3. Risk profile calculation (MUST SHOW)
4. Architecture explanation (SHOULD SHOW)
5. Monitoring & alarms (SHOULD SHOW)
6. Threshold tuning (NICE TO HAVE)

---

## PRESENTER NOTES

### Shannon Brazil (Host)

**Role**: Moderator, audience advocate, storyteller

**Key Responsibilities**:
- Set the tone and energy level
- Ask clarifying questions on behalf of the audience
- Manage transitions between segments
- Keep the stream on schedule
- Engage with chat and moderate Q&A

**Presentation Style**:
- Conversational and accessible
- Ask "why" and "how" questions
- Translate technical concepts for broader audience
- Maintain energy and enthusiasm
- Use analogies and real-world examples

**Key Phrases to Use**:
- "So what does that mean for developers?"
- "Let me make sure I understand..."
- "Here's why this matters..."
- "The key takeaway is..."
- "Great question from chat..."

**Timing Cues**:
- Check clock at 15, 30, 45, and 55-minute marks
- Signal to Varma if running long (hand gesture or chat message)
- Be prepared to cut or expand segments as needed

---

### Varma Gottumukkala (Technical Expert)

**Role**: Technical demonstrator, subject matter expert

**Key Responsibilities**:
- Execute all technical demonstrations
- Explain architecture and code
- Answer technical questions
- Troubleshoot issues in real-time
- Provide deep technical insights

**Presentation Style**:
- Clear and methodical
- Show, don't just tell
- Use concrete examples
- Explain the "why" behind technical decisions
- Acknowledge complexity but make it accessible

**Key Phrases to Use**:
- "Let me show you what that looks like..."
- "Here's what's happening under the hood..."
- "The key insight is..."
- "This is important because..."
- "Let's see this in action..."

**Technical Preparation**:
- Test all demo scripts 30 minutes before stream
- Have backup commands in clipboard manager
- Keep AWS Console tabs organized
- Monitor CloudWatch during demonstrations
- Have troubleshooting commands ready

**If Demo Fails**:
- Stay calm and acknowledge the issue
- Explain what should have happened
- Switch to backup content or pre-recorded video
- Use the opportunity to discuss real-world troubleshooting

---

## CHAT MODERATION GUIDELINES

### Chat Moderator Responsibilities

**During Stream**:
- Welcome viewers as they join
- Answer basic questions
- Flag good questions for hosts
- Remove spam or inappropriate content
- Share links (GitHub repo, documentation)
- Encourage engagement

**Question Prioritization**:
1. **High Priority**: Technical questions about implementation
2. **Medium Priority**: Questions about use cases and adaptations
3. **Low Priority**: General AWS questions (redirect to documentation)
4. **Ignore**: Off-topic, spam, or inappropriate content

**Sample Responses**:
- "Great question! I'll flag this for Shannon and Varma."
- "That's covered in the GitHub repo: [link]"
- "We'll address that in the Q&A section."
- "For general AWS questions, check out: [link]"

---

## POST-STREAM CHECKLIST

### Immediate (Within 1 Hour)

- [ ] Save stream recording from all platforms
- [ ] Export chat logs
- [ ] Screenshot key moments (metrics, diagrams, results)
- [ ] Note any technical issues for post-mortem
- [ ] Respond to urgent questions in chat/comments

### Short-Term (Within 24 Hours)

- [ ] Upload edited recording to YouTube
- [ ] Publish blog post with detailed walkthrough
- [ ] Share GitHub repository link on social media
- [ ] Create highlight clips for social media
- [ ] Send thank-you message to participants
- [ ] Update documentation based on questions received

### Long-Term (Within 1 Week)

- [ ] Analyze viewer metrics (peak viewers, drop-off points)
- [ ] Review chat logs for common questions
- [ ] Update demo materials based on feedback
- [ ] Plan follow-up content or streams
- [ ] Conduct team post-mortem meeting

---

## TECHNICAL REQUIREMENTS CHECKLIST

### Pre-Stream (T-30 Minutes)

**Infrastructure**:
- [ ] CloudFormation stack deployed and healthy
- [ ] All Lambda functions responding
- [ ] DynamoDB table populated with test data
- [ ] Aurora cluster accessible
- [ ] Secrets Manager secrets created
- [ ] CloudWatch alarms configured
- [ ] SNS email subscription confirmed

**Workstation**:
- [ ] Terminal configured with large font (18pt+)
- [ ] VS Code with syntax highlighting
- [ ] AWS Console logged in with correct account
- [ ] Browser tabs organized and labeled
- [ ] Clipboard manager loaded with commands
- [ ] Screen resolution set to 1920x1080
- [ ] Notifications disabled (Do Not Disturb mode)

**Streaming**:
- [ ] OBS or streaming software configured
- [ ] All scenes tested (cameras, screen share, splits)
- [ ] Audio levels tested and balanced
- [ ] Stream keys configured for all platforms
- [ ] Backup recording started locally
- [ ] Internet connection stable (>10 Mbps upload)

**Content**:
- [ ] Architecture diagrams loaded
- [ ] Backup slides ready
- [ ] Pre-recorded demo videos ready
- [ ] GitHub repo open in browser
- [ ] Demo scripts tested end-to-end
- [ ] Environment variables exported

---

## EMERGENCY CONTACTS

**AWS Support**: [Support link]  
**Streaming Platform Support**: [Platform links]  
**Technical Backup**: [Contact info]  
**Production Team Lead**: [Contact info]

---

## SCRIPT APPROVAL

**Reviewed by**:
- [ ] Shannon Brazil (Host)
- [ ] Varma Gottumukkala (Technical Expert)
- [ ] Technical Director
- [ ] AWS Marketing Team
- [ ] AWS Security Team (for security claims)

**Approved on**: _______________

**Final Rehearsal**: _______________

---

