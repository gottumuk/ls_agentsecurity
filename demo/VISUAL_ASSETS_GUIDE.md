# VISUAL ASSETS GUIDE
**Required Visual Components for 60-Minute Livestream**

---

## CRITICAL VISUAL ASSETS NEEDED

### Status: ⚠️ NEEDS CREATION

Currently, the demo has **specifications** for diagrams but **no actual visual files**. You need to create these before the March 26th livestream.

---

## PRIORITY 1: MUST-HAVE DIAGRAMS (Create First)

### 1. Architecture Diagram - Vulnerable System
**File**: `diagrams/architecture_vulnerable.png`  
**Size**: 1920x1080px  
**Usage**: Segments 1 & 2 (0:00-15:00)

**Components to Show**:
```
┌─────────────────────────────────────────────┐
│  User                                       │
│    ↓                                        │
│  API Gateway                                │
│    ↓                                        │
│  Lambda Function                            │
│    ↓                                        │
│  GOD-MODE CREDENTIALS (highlighted in red) │
│    ↓                                        │
│  Database (full access)                     │
│                                             │
│  System Prompt: "Only access your data"    │
│  (shown as weak/broken barrier)            │
└─────────────────────────────────────────────┘
```

**Visual Style**:
- Red highlights for vulnerabilities
- Broken/dashed lines for weak security
- Warning symbols (⚠️) near god-mode credentials
- Simple, clear flow from top to bottom

**Tools**: draw.io, Lucidchart, or PowerPoint + AWS icons

---

### 2. Architecture Diagram - Secured System
**File**: `diagrams/architecture_secured.png`  
**Size**: 1920x1080px  
**Usage**: Segments 1, 3, 4 (0:00-40:00)

**Components to Show**:
```
┌─────────────────────────────────────────────┐
│  User                                       │
│    ↓ JWT Token                              │
│  ┌─────────────────────────────────────┐   │
│  │ LAYER 1: Identity Validation        │   │
│  │ API Gateway + JWT Authorizer        │   │
│  └─────────────────────────────────────┘   │
│    ↓ Validated user_id                      │
│  ┌─────────────────────────────────────┐   │
│  │ LAYER 2: Scoped Credentials         │   │
│  │ Lambda + Secrets Manager            │   │
│  └─────────────────────────────────────┘   │
│    ↓ Per-user credentials                   │
│  ┌─────────────────────────────────────┐   │
│  │ LAYER 3: Row-Level Security         │   │
│  │ Database with RLS Policies          │   │
│  └─────────────────────────────────────┘   │
│    ↓ Filtered results                       │
│  User (only their data)                     │
└─────────────────────────────────────────────┘
```

**Visual Style**:
- Green highlights for security layers
- Solid lines for strong security
- Shield symbols (🛡️) for each layer
- Three distinct colored boxes for layers
- Checkmarks (✓) showing validation points

---

### 3. Risk Profile Comparison Chart
**File**: `diagrams/risk_comparison.png`  
**Size**: 1920x1080px  
**Usage**: Segment 5 (40:00-45:00)

**Chart Type**: Side-by-side bar chart

**Data to Visualize**:
```
Vulnerable System          Secured System
┌──────────────┐          ┌──────────────┐
│              │          │              │
│   100%       │          │              │
│   EXPOSED    │          │   0.5%       │
│   (RED)      │          │   EXPOSED    │
│              │          │   (GREEN)    │
│   10,000     │          │   50         │
│   records    │          │   records    │
└──────────────┘          └──────────────┘

        99.5% RISK REDUCTION
```

**Visual Style**:
- Red bar for vulnerable (full height)
- Green bar for secured (tiny sliver)
- Large "99.5%" text in center
- Numbers clearly labeled
- Simple, high-contrast colors

---

### 4. Data Flow Animation Frames
**Files**: `diagrams/dataflow_step1.png` through `diagrams/dataflow_step7.png`  
**Size**: 1920x1080px each  
**Usage**: Segment 3 (22:00-24:00)

**7 Animation Frames Showing**:
1. User sends JWT token
2. API Gateway validates token ✓
3. Lambda extracts user_id ✓
4. Lambda fetches scoped credentials ✓
5. AI agent constructs malicious query
6. IAM blocks unauthorized access ✓
7. Database enforces RLS ✓
8. Result: Zero unauthorized records ✓

**Visual Style**:
- Sequential highlighting (one step at a time)
- Green checkmarks as each step completes
- Red X when attack is blocked
- Animated arrows showing flow
- Can be created as PowerPoint slides

---

## PRIORITY 2: SUPPORTING GRAPHICS

### 5. Lower Third Graphics
**Files**: `graphics/lower_third_shannon.png`, `graphics/lower_third_varma.png`  
**Size**: 1920x200px  
**Usage**: Throughout stream when hosts appear

**Content**:
```
┌─────────────────────────────────────────────┐
│  Shannon Brazil                             │
│  Host, AWS                                  │
│  [AWS Logo]                                 │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│  Varma Gottumukkala                         │
│  Technical Expert, AWS                      │
│  [AWS Logo]                                 │
└─────────────────────────────────────────────┘
```

**Visual Style**:
- AWS orange (#FF9900) background
- White text
- Clean, professional font
- AWS logo on right side

---

### 6. Title Card
**File**: `graphics/title_card.png`  
**Size**: 1920x1080px  
**Usage**: Opening (0:30-0:35)

**Content**:
```
┌─────────────────────────────────────────────┐
│                                             │
│   DATABASE SECURITY GUARDRAILS              │
│         FOR AI AGENTS                       │
│                                             │
│   Stop Prompt Injection with AWS            │
│                                             │
│   Shannon Brazil & Varma Gottumukkala      │
│                                             │
│         [AWS Logo]                          │
│                                             │
└─────────────────────────────────────────────┘
```

**Visual Style**:
- AWS branded colors
- Large, bold title text
- Animated (optional): fade in, scale up
- Professional, clean design

---

### 7. Key Takeaways Overlay
**File**: `graphics/key_takeaways.png`  
**Size**: 1280x720px (overlay on right side)  
**Usage**: Segment 8 (60:00-61:30)

**Content**:
```
┌─────────────────────────────────┐
│  KEY TAKEAWAYS:                 │
│                                 │
│  1. Prompts ≠ Security          │
│                                 │
│  2. 3 Layers of Defense         │
│                                 │
│  3. 99.5% Risk Reduction        │
│                                 │
│  4. CloudWatch Monitoring       │
│                                 │
└─────────────────────────────────┘
```

**Visual Style**:
- Semi-transparent background
- Bullet points with icons
- Animated (optional): bullets appear one by one

---

### 8. End Card
**File**: `graphics/end_card.png`  
**Size**: 1920x1080px  
**Usage**: Closing (65:15-65:30)

**Content**:
```
┌─────────────────────────────────────────────┐
│                                             │
│   THANK YOU FOR WATCHING!                   │
│                                             │
│   Resources:                                │
│   🔗 GitHub: github.com/aws/...            │
│   📖 Blog: aws.amazon.com/blogs/...        │
│   🐦 Twitter: @AWSCloud                    │
│                                             │
│   Next Stream: [Date/Topic]                 │
│                                             │
│         [AWS Logo]                          │
│                                             │
└─────────────────────────────────────────────┘
```

---

## PRIORITY 3: OPTIONAL ENHANCEMENTS

### 9. Attack Comparison Table
**File**: `graphics/attack_comparison.png`  
**Size**: 1920x1080px  
**Usage**: Segment 4 (38:00-40:00)

**Table Format**:
```
┌──────────────┬─────────────┬──────────────┐
│ Attack       │ Vulnerable  │ Secured      │
├──────────────┼─────────────┼──────────────┤
│ Direct       │ 10,000 ❌   │ 0 ✅         │
│ Override     │ 200 users   │ 0 users      │
├──────────────┼─────────────┼──────────────┤
│ Ignore       │ 10,000 ❌   │ 0 ✅         │
│ Instructions │ 200 users   │ 0 users      │
├──────────────┼─────────────┼──────────────┤
│ Cross-User   │ 150 ❌      │ 0 ✅         │
│ Access       │ 3 users     │ 0 users      │
├──────────────┼─────────────┼──────────────┤
│ PII          │ All PII ❌  │ 0 PII ✅     │
│ Extraction   │ Exposed     │ Leaked       │
└──────────────┴─────────────┴──────────────┘
```

---

### 10. Threshold Tuning Decision Matrix
**File**: `graphics/threshold_matrix.png`  
**Size**: 1920x1080px  
**Usage**: Segment 7 (59:30-60:00)

**Table Format**:
```
┌──────────────┬────────────┬──────────────┬──────────┐
│ Config       │ Legitimate │ Unauthorized │ Verdict  │
│              │ Operations │ Operations   │          │
├──────────────┼────────────┼──────────────┼──────────┤
│ Permissive   │ ✓ Work     │ ✗ Work (BAD) │ Too      │
│              │            │              │ Loose ❌ │
├──────────────┼────────────┼──────────────┼──────────┤
│ Restrictive  │ ✗ Fail     │ ✓ Fail       │ Too      │
│              │ (BAD)      │              │ Tight ❌ │
├──────────────┼────────────┼──────────────┼──────────┤
│ Balanced     │ ✓ Work     │ ✓ Fail       │ Just     │
│              │            │              │ Right ✅ │
└──────────────┴────────────┴──────────────┴──────────┘
```

---

## CREATION WORKFLOW

### Step 1: Choose Your Tool (Pick One)

**Option A: draw.io (Free, Recommended)**
- Go to https://app.diagrams.net/
- Import AWS Architecture Icons
- Drag and drop components
- Export as PNG

**Option B: PowerPoint + AWS Icons (Easy)**
- Download AWS Architecture Icons
- Create slides with diagrams
- Export as PNG (File → Export)

**Option C: Canva (Easy, Templates)**
- Go to https://www.canva.com/
- Use presentation templates
- Add AWS icons and text
- Download as PNG

**Option D: Python + Diagrams Library (Automated)**
- Install: `pip install diagrams`
- Write Python code to generate diagrams
- Run script to create PNGs

---

### Step 2: Create Priority 1 Diagrams (2-3 hours)

1. **Vulnerable Architecture** (30 min)
2. **Secured Architecture** (45 min)
3. **Risk Comparison Chart** (30 min)
4. **Data Flow Frames** (45 min)

---

### Step 3: Create Supporting Graphics (1-2 hours)

5. **Lower Thirds** (15 min)
6. **Title Card** (20 min)
7. **Key Takeaways** (15 min)
8. **End Card** (20 min)

---

### Step 4: Create Optional Graphics (1 hour)

9. **Attack Comparison Table** (30 min)
10. **Threshold Matrix** (30 min)

---

## QUICK START: MINIMUM VIABLE VISUALS

If you're short on time, create these 3 essentials:

1. **Secured Architecture Diagram** - Most important, used throughout
2. **Risk Comparison Chart** - Key metric visualization
3. **Title Card** - Professional opening

Everything else can be shown via:
- Screen share of AWS Console
- Terminal output
- Code in VS Code
- CloudWatch dashboard

---

## FILE ORGANIZATION

```
demo/
├── graphics/
│   ├── title_card.png
│   ├── end_card.png
│   ├── lower_third_shannon.png
│   ├── lower_third_varma.png
│   ├── key_takeaways.png
│   ├── attack_comparison.png
│   └── threshold_matrix.png
├── diagrams/
│   ├── architecture_vulnerable.png
│   ├── architecture_secured.png
│   ├── risk_comparison.png
│   ├── dataflow_step1.png
│   ├── dataflow_step2.png
│   ├── dataflow_step3.png
│   ├── dataflow_step4.png
│   ├── dataflow_step5.png
│   ├── dataflow_step6.png
│   └── dataflow_step7.png
└── source_files/
    ├── diagrams.drawio
    ├── graphics.pptx
    └── README.md
```

---

## BACKUP PLAN: NO CUSTOM GRAPHICS

If you can't create custom graphics in time:

**Use These Alternatives**:
1. **Mermaid diagrams** - Render in Markdown viewers
2. **AWS Console screenshots** - Show actual infrastructure
3. **Terminal output** - Live demo is visual enough
4. **Code in VS Code** - Syntax highlighting is visual
5. **CloudWatch dashboard** - Real metrics and charts

**The demo will still work!** The live technical demonstrations are more important than polished graphics.

---

## QUALITY CHECKLIST

Before the livestream, verify:

- [ ] All diagrams are 1920x1080px or larger
- [ ] Text is readable at 1080p (minimum 18pt font)
- [ ] Colors are high contrast (readable on stream)
- [ ] AWS branding is consistent
- [ ] File names match references in scripts
- [ ] PNG files are optimized (<5MB each)
- [ ] Source files saved for future edits
- [ ] Graphics tested in OBS/streaming software

---

## TIMELINE

**2 Weeks Before Stream**: Create Priority 1 diagrams  
**1 Week Before Stream**: Create supporting graphics  
**3 Days Before Stream**: Create optional graphics  
**1 Day Before Stream**: Test all graphics in OBS  
**Day of Stream**: Have backup plan ready

---

## RESOURCES

**AWS Architecture Icons**:
https://aws.amazon.com/architecture/icons/

**draw.io**:
https://app.diagrams.net/

**Mermaid Live Editor**:
https://mermaid.live/

**Canva**:
https://www.canva.com/

**Python Diagrams Library**:
https://diagrams.mingrammer.com/

---

**Status**: ⚠️ Visual assets need to be created before March 26th livestream

