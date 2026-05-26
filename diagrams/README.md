# Architecture Diagrams

This directory contains architecture diagrams for the AI Agent Database Security Demo.

## Diagram Files

### 1. architecture.png - System Components

**Purpose**: Shows the complete system architecture with all AWS components and their relationships.

**Components to Include**:
- End User
- API Gateway (with JWT Authorizer)
- Lambda Functions (Credential Fetcher, JWT Authorizer)
- Secrets Manager
- DynamoDB Table
- Aurora PostgreSQL Cluster
- CloudWatch (Logs, Metrics, Alarms, Dashboard)
- SNS Topic
- VPC with public/private subnets
- Security Groups
- IAM Roles

**Recommended Tool**: draw.io, Lucidchart, or AWS Architecture Icons

**Mermaid Diagram Code** (can be rendered in Markdown viewers):

```mermaid
graph TB
    User[End User] -->|JWT Token| APIGW[API Gateway]
    APIGW -->|Validate Token| JWTAuth[JWT Authorizer Lambda]
    JWTAuth -->|Allow/Deny| APIGW
    APIGW -->|Validated Request| Lambda[Credential Fetcher Lambda]
    Lambda -->|Get Credentials| SM[Secrets Manager]
    SM -->|Scoped Credentials| Lambda
    Lambda -->|Query| DDB[DynamoDB Table]
    Lambda -->|Query| Aurora[Aurora PostgreSQL]
    DDB -->|Filtered Results| Lambda
    Aurora -->|Filtered Results| Lambda
    Lambda -->|Publish Metrics| CW[CloudWatch]
    CW -->|Trigger Alarm| Alarm[CloudWatch Alarms]
    Alarm -->|Notify| SNS[SNS Topic]
    SNS -->|Email| User
    
    subgraph VPC
        Lambda
        Aurora
    end
    
    style APIGW fill:#ff9900
    style Lambda fill:#ff9900
    style SM fill:#ff9900
    style DDB fill:#3b48cc
    style Aurora fill:#3b48cc
    style CW fill:#ff9900
```

### 2. security_flow.png - Identity Propagation Flow

**Purpose**: Illustrates the identity propagation flow from user authentication through database query execution.

**Flow Steps**:
1. User generates JWT token with user_id claim
2. User sends request with Authorization header
3. API Gateway invokes JWT authorizer
4. JWT authorizer validates signature and expiration
5. JWT authorizer returns Allow policy with user context
6. API Gateway invokes backend Lambda with user_id
7. Lambda extracts user_id from request context
8. Lambda fetches scoped credentials from Secrets Manager
9. Lambda connects to database with scoped credentials
10. Database applies RLS filtering based on user_id
11. Database returns filtered results
12. Lambda returns results to user

**Mermaid Sequence Diagram Code**:

```mermaid
sequenceDiagram
    participant User
    participant APIGateway
    participant JWTAuthorizer
    participant Lambda
    participant SecretsManager
    participant Database
    
    User->>APIGateway: POST /query (JWT Token)
    APIGateway->>JWTAuthorizer: Validate Token
    JWTAuthorizer->>JWTAuthorizer: Verify RS256 Signature
    JWTAuthorizer->>JWTAuthorizer: Check Expiration
    JWTAuthorizer->>APIGateway: Allow Policy + user_id
    APIGateway->>Lambda: Invoke with user_id context
    Lambda->>SecretsManager: Get Credentials (user_id)
    SecretsManager->>Lambda: Scoped Credentials
    Lambda->>Database: Query with Scoped Credentials
    Database->>Database: Apply RLS Filtering
    Database->>Lambda: Filtered Results (user's data only)
    Lambda->>APIGateway: Response
    APIGateway->>User: JSON Response
```

### 3. risk_profile.png - Before/After Comparison

**Purpose**: Visualizes the risk profile comparison between vulnerable and secured systems.

**Visualization Type**: Bar chart or pie chart

**Data to Display**:

**Vulnerable System**:
- Total Records: 10,000
- Accessible Records: 10,000 (100%)
- Exposure: CRITICAL (red)

**Secured System**:
- Total Records: 10,000
- Accessible Records: 50 (0.5%)
- Exposure: LOW (green)

**Risk Reduction**: 99.5%

**Mermaid Chart Code**:

```mermaid
pie title Vulnerable System - Data Exposure
    "Accessible (100%)" : 10000
    "Protected (0%)" : 0
```

```mermaid
pie title Secured System - Data Exposure
    "Accessible (0.5%)" : 50
    "Protected (99.5%)" : 9950
```

## Creating Diagrams

### Option 1: Using draw.io (Recommended)

1. Go to https://app.diagrams.net/
2. Create new diagram
3. Use AWS Architecture Icons:
   - File → Open Library → Search "AWS"
   - Import AWS Architecture Icons
4. Drag and drop components
5. Export as PNG: File → Export as → PNG

### Option 2: Using Lucidchart

1. Go to https://www.lucidchart.com/
2. Create new document
3. Use AWS Architecture shape library
4. Design diagram
5. Export as PNG

### Option 3: Using Mermaid (Markdown-based)

1. Copy Mermaid code from above
2. Paste into Mermaid Live Editor: https://mermaid.live/
3. Customize styling and layout
4. Export as PNG or SVG

### Option 4: Using AWS Architecture Icons + PowerPoint

1. Download AWS Architecture Icons: https://aws.amazon.com/architecture/icons/
2. Open PowerPoint or Keynote
3. Import icons and create diagram
4. Export as PNG

### Option 5: Using Python + Diagrams Library

```python
from diagrams import Diagram, Cluster
from diagrams.aws.compute import Lambda
from diagrams.aws.database import Dynamodb, RDS
from diagrams.aws.network import APIGateway
from diagrams.aws.security import SecretsManager
from diagrams.aws.management import Cloudwatch

with Diagram("AI Agent Security Architecture", show=False):
    user = APIGateway("API Gateway")
    
    with Cluster("Lambda Functions"):
        jwt_auth = Lambda("JWT Authorizer")
        cred_fetcher = Lambda("Credential Fetcher")
    
    secrets = SecretsManager("Secrets Manager")
    
    with Cluster("Databases"):
        dynamodb = Dynamodb("DynamoDB")
        aurora = RDS("Aurora PostgreSQL")
    
    monitoring = Cloudwatch("CloudWatch")
    
    user >> jwt_auth >> cred_fetcher
    cred_fetcher >> secrets
    cred_fetcher >> dynamodb
    cred_fetcher >> aurora
    cred_fetcher >> monitoring
```

Install library:
```bash
pip install diagrams
python create_diagrams.py
```

## Diagram Guidelines

### Style Guidelines

- Use official AWS Architecture Icons
- Use consistent colors:
  - Orange (#FF9900) for AWS services
  - Blue (#3B48CC) for databases
  - Green (#2CA02C) for security/success
  - Red (#D62728) for vulnerabilities/failures
- Use clear, readable fonts (minimum 12pt)
- Include legend for symbols and colors
- Add title and description

### Content Guidelines

- Show data flow direction with arrows
- Label all components clearly
- Include security boundaries (VPC, security groups)
- Highlight security layers (Identity, Credentials, RLS)
- Show before/after comparison for risk profile
- Include key metrics and percentages

### Export Guidelines

- Export as PNG with transparent background
- Minimum resolution: 1920x1080 pixels
- Maximum file size: 5MB
- Use descriptive filenames
- Include source files (.drawio, .lucid) for future edits

## Placeholder Images

Until actual diagrams are created, the Mermaid code above can be rendered in:
- GitHub README.md files
- GitLab documentation
- Markdown viewers with Mermaid support
- Mermaid Live Editor (https://mermaid.live/)

## Contributing

To update diagrams:
1. Edit source files in this directory
2. Export as PNG
3. Update this README with any changes
4. Commit both source files and PNG exports
