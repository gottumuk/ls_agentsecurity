#!/usr/bin/env python3
"""
Generate architecture diagrams for the AI Agent Database Security Demo.

This script uses the 'diagrams' library to automatically generate
architecture diagrams as PNG files.

Installation:
    pip install diagrams

Usage:
    python scripts/generate_diagrams.py

Output:
    diagrams/architecture_vulnerable.png
    diagrams/architecture_secured.png
    diagrams/architecture_complete.png
"""

import os
from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import Lambda
from diagrams.aws.database import Dynamodb, RDS
from diagrams.aws.network import APIGateway
from diagrams.aws.security import SecretsManager, IAM
from diagrams.aws.management import Cloudwatch
from diagrams.aws.integration import SNS
from diagrams.aws.network import VPC
from diagrams.aws.ml import Sagemaker  # Using Sagemaker icon for Bedrock
from diagrams.onprem.client import User

# Create diagrams directory if it doesn't exist
os.makedirs("diagrams", exist_ok=True)

# Configuration
GRAPH_ATTRS = {
    "fontsize": "14",
    "fontname": "Arial",
    "bgcolor": "white",
    "pad": "0.5",
}


def create_vulnerable_architecture():
    """Create diagram showing vulnerable system architecture."""
    print("Creating vulnerable architecture diagram...")
    
    with Diagram(
        "Vulnerable System - God-Mode Credentials",
        filename="diagrams/architecture_vulnerable",
        show=False,
        direction="TB",
        graph_attr=GRAPH_ATTRS
    ):
        user = User("End User")
        api_gateway = APIGateway("API Gateway")
        
        with Cluster("AI Agent (Lambda)"):
            lambda_func = Lambda("Agent Handler\n(God-Mode Credentials)")
            bedrock = Sagemaker("Bedrock API\n(Claude Sonnet 4.5)")
        
        with Cluster("Databases"):
            dynamodb = Dynamodb("DynamoDB\n(Full Access)")
            aurora = RDS("Aurora PostgreSQL\n(Full Access)")
        
        # Flow
        user >> Edge(label="Request") >> api_gateway
        api_gateway >> Edge(label="Invoke") >> lambda_func
        lambda_func >> Edge(label="NL Query", style="dashed") >> bedrock
        bedrock >> Edge(label="Tool Calls", style="dashed") >> lambda_func
        lambda_func >> Edge(label="Query\n(Unrestricted)", color="red") >> dynamodb
        lambda_func >> Edge(label="Query\n(Unrestricted)", color="red") >> aurora
        dynamodb >> Edge(label="All Data", color="red") >> lambda_func
        aurora >> Edge(label="All Data", color="red") >> lambda_func
        lambda_func >> Edge(label="Response") >> user
        
    print("✓ Created: diagrams/architecture_vulnerable.png")


def create_secured_architecture():
    """Create diagram showing secured system architecture with 3 layers."""
    print("Creating secured architecture diagram...")
    
    with Diagram(
        "Secured System - Three Layers of Defense",
        filename="diagrams/architecture_secured",
        show=False,
        direction="TB",
        graph_attr=GRAPH_ATTRS
    ):
        user = User("End User")
        
        with Cluster("Layer 1: Identity Validation"):
            api_gateway = APIGateway("API Gateway")
            jwt_auth = Lambda("JWT Authorizer")
        
        with Cluster("Layer 2: AI Agent with Scoped Credentials"):
            agent_handler = Lambda("Agent Handler\n(Scoped Credentials)")
            bedrock = Sagemaker("Bedrock API\n(Claude Sonnet 4.5)")
            secrets = SecretsManager("IAM Session Tags\n+ RLS Variables")
        
        with Cluster("Layer 3: Row-Level Security"):
            with Cluster("Databases with RLS"):
                dynamodb = Dynamodb("DynamoDB\n(Partition Key Isolation)")
                aurora = RDS("Aurora PostgreSQL\n(RLS Policies)")
        
        # Flow
        user >> Edge(label="JWT Token") >> api_gateway
        api_gateway >> Edge(label="Validate") >> jwt_auth
        jwt_auth >> Edge(label="Allow + user_id", color="green") >> api_gateway
        api_gateway >> Edge(label="Invoke with user_id") >> agent_handler
        agent_handler >> Edge(label="Setup Scoped Access") >> secrets
        agent_handler >> Edge(label="NL Query", style="dashed") >> bedrock
        bedrock >> Edge(label="Tool Calls", style="dashed") >> agent_handler
        agent_handler >> Edge(label="Query\n(Scoped)", color="green") >> dynamodb
        agent_handler >> Edge(label="Query\n(RLS Filtered)", color="green") >> aurora
        dynamodb >> Edge(label="User's Data Only", color="green") >> agent_handler
        aurora >> Edge(label="User's Data Only", color="green") >> agent_handler
        agent_handler >> Edge(label="Response") >> user
        
    print("✓ Created: diagrams/architecture_secured.png")


def create_complete_architecture():
    """Create complete architecture diagram with all components."""
    print("Creating complete architecture diagram...")
    
    with Diagram(
        "Complete System Architecture",
        filename="diagrams/architecture_complete",
        show=False,
        direction="TB",
        graph_attr=GRAPH_ATTRS
    ):
        user = User("End User")
        
        with Cluster("API Layer"):
            api_gateway = APIGateway("API Gateway")
            jwt_auth = Lambda("JWT Authorizer")
        
        with Cluster("AI Agent Layer"):
            agent_handler = Lambda("Agent Handler\n(calls Bedrock + executes tools)")
            bedrock = Sagemaker("Bedrock API\n(Claude Sonnet 4.5)")
            risk_calc = Lambda("Risk Calculator")
        
        with Cluster("Security Layer"):
            iam = IAM("IAM Session Tags\n+ RLS Variables")
        
        with Cluster("VPC"):
            with Cluster("Data Layer"):
                dynamodb = Dynamodb("DynamoDB")
                aurora = RDS("Aurora PostgreSQL")
        
        with Cluster("Monitoring Layer"):
            cloudwatch = Cloudwatch("CloudWatch")
            sns = SNS("SNS Notifications")
        
        # Flows
        user >> api_gateway
        api_gateway >> jwt_auth
        jwt_auth >> api_gateway
        api_gateway >> agent_handler
        api_gateway >> risk_calc
        
        agent_handler >> Edge(style="dashed") >> bedrock
        agent_handler >> iam
        agent_handler >> dynamodb
        agent_handler >> aurora
        
        agent_handler >> cloudwatch
        risk_calc >> cloudwatch
        cloudwatch >> sns
        sns >> user
        
    print("✓ Created: diagrams/architecture_complete.png")


def create_monitoring_architecture():
    """Create diagram showing monitoring and alerting architecture."""
    print("Creating monitoring architecture diagram...")
    
    with Diagram(
        "Monitoring & Alerting Architecture",
        filename="diagrams/architecture_monitoring",
        show=False,
        direction="LR",
        graph_attr=GRAPH_ATTRS
    ):
        with Cluster("Lambda Functions"):
            lambda_func = Lambda("Credential Fetcher")
        
        with Cluster("CloudWatch"):
            logs = Cloudwatch("Logs")
            metrics = Cloudwatch("Metrics")
            alarms = Cloudwatch("Alarms")
            dashboard = Cloudwatch("Dashboard")
        
        sns = SNS("SNS Topic")
        user = User("Security Team")
        
        # Flows
        lambda_func >> Edge(label="Log Events") >> logs
        lambda_func >> Edge(label="Publish Metrics") >> metrics
        metrics >> Edge(label="Evaluate") >> alarms
        metrics >> Edge(label="Visualize") >> dashboard
        alarms >> Edge(label="Trigger", color="red") >> sns
        sns >> Edge(label="Email/SMS") >> user
        
    print("✓ Created: diagrams/architecture_monitoring.png")


def main():
    """Generate all diagrams."""
    print("=" * 60)
    print("AI Agent Database Security Demo - Diagram Generator")
    print("=" * 60)
    print()
    
    try:
        create_vulnerable_architecture()
        create_secured_architecture()
        create_complete_architecture()
        create_monitoring_architecture()
        
        print()
        print("=" * 60)
        print("✓ All diagrams created successfully!")
        print("=" * 60)
        print()
        print("Generated files:")
        print("  - diagrams/architecture_vulnerable.png")
        print("  - diagrams/architecture_secured.png")
        print("  - diagrams/architecture_complete.png")
        print("  - diagrams/architecture_monitoring.png")
        print()
        print("Next steps:")
        print("  1. Review the generated diagrams")
        print("  2. Customize colors/labels if needed")
        print("  3. Create additional graphics (title card, end card, etc.)")
        print("  4. Test graphics in OBS/streaming software")
        print()
        
    except ImportError:
        print()
        print("ERROR: 'diagrams' library not installed")
        print()
        print("Install with:")
        print("  pip install diagrams")
        print()
        print("Or install Graphviz first:")
        print("  macOS: brew install graphviz")
        print("  Ubuntu: sudo apt-get install graphviz")
        print("  Windows: Download from https://graphviz.org/download/")
        print()
        return 1
    
    except Exception as e:
        print()
        print(f"ERROR: Failed to generate diagrams: {e}")
        print()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
