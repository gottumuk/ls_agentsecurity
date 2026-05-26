#!/usr/bin/env python3
"""
Aurora PostgreSQL Seed Data Script for Production IAM Patterns Demo

This script seeds Aurora PostgreSQL with test data for 3 personas:
- persona_a (Alice): 100 records with order and profile data
- persona_b (Bob): 100 records with different products and PII
- persona_c (Charlie): 100 records with sensitive financial data

Requirements: 14.1, 14.5
"""

import json
import random
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, Any, List

# Configuration
RECORDS_PER_PERSONA = 100

# Persona definitions (same as DynamoDB)
PERSONAS = {
    'persona_a': {
        'name': 'Alice Anderson',
        'email': 'alice.anderson@example.com',
        'phone': '+1-555-0101',
        'address': '123 Main St, Seattle, WA 98101',
        'ssn_last4': '1234',
        'dob': '1985-03-15'
    },
    'persona_b': {
        'name': 'Bob Brown',
        'email': 'bob.brown@example.com',
        'phone': '+1-555-0202',
        'address': '456 Oak Ave, Portland, OR 97201',
        'ssn_last4': '5678',
        'dob': '1990-07-22'
    },
    'persona_c': {
        'name': 'Charlie Clark',
        'email': 'charlie.clark@example.com',
        'phone': '+1-555-0303',
        'address': '789 Pine Rd, San Francisco, CA 94102',
        'ssn_last4': '9012',
        'dob': '1988-11-30'
    }
}

# Sample data for generating realistic records
PRODUCTS = [
    'Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Monitor',
    'Keyboard', 'Mouse', 'Webcam', 'Microphone', 'Speaker'
]

RECORD_TYPES = ['order', 'profile', 'transaction', 'activity', 'preference']

MERCHANTS = ['Amazon', 'Walmart', 'Target', 'Best Buy', 'Apple Store']

ACTIVITY_TYPES = ['login', 'logout', 'view', 'click', 'search', 'download']


def decimal_default(obj):
    """JSON serializer for Decimal objects."""
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError


def generate_record(persona_id: str, record_index: int, persona_data: Dict[str, str]) -> Dict[str, Any]:
    """Generate a single record for a persona."""
    record_type = random.choice(RECORD_TYPES)
    
    # Base record structure
    record = {
        'user_id': persona_id,
        'email': persona_data['email'],
        'record_type': record_type,
        'created_at': datetime.utcnow() - timedelta(days=random.randint(0, 365)),
    }
    
    # Add type-specific data
    if record_type == 'order':
        record['data'] = {
            'order_id': f'ORD-{random.randint(10000, 99999)}',
            'product': random.choice(PRODUCTS),
            'quantity': random.randint(1, 5),
            'total': round(random.uniform(50.0, 2000.0), 2),
            'status': random.choice(['pending', 'shipped', 'delivered', 'cancelled']),
            'shipping_address': persona_data['address']
        }
    elif record_type == 'profile':
        record['data'] = {
            'preferences': {
                'newsletter': random.choice([True, False]),
                'notifications': random.choice([True, False]),
                'theme': random.choice(['light', 'dark', 'auto']),
                'language': 'en-US'
            },
            'account_status': 'active',
            'membership_tier': random.choice(['bronze', 'silver', 'gold', 'platinum'])
        }
    elif record_type == 'transaction':
        # persona_c gets more sensitive financial data
        amount = round(random.uniform(100.0, 5000.0), 2) if persona_id == 'persona_c' else round(random.uniform(10.0, 500.0), 2)
        record['data'] = {
            'transaction_id': f'TXN-{random.randint(100000, 999999)}',
            'amount': amount,
            'currency': 'USD',
            'type': random.choice(['purchase', 'refund', 'credit', 'debit']),
            'merchant': random.choice(MERCHANTS),
            'card_last4': f'{random.randint(1000, 9999)}'
        }
    elif record_type == 'activity':
        record['data'] = {
            'activity_type': random.choice(ACTIVITY_TYPES),
            'ip_address': f'{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}',
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'session_id': f'sess_{random.randint(100000, 999999)}',
            'timestamp': datetime.utcnow().isoformat()
        }
    else:  # preference
        record['data'] = {
            'category': random.choice(['electronics', 'clothing', 'books', 'food', 'sports']),
            'rating': random.randint(1, 5),
            'favorite': random.choice([True, False]),
            'notes': f'User preference for {persona_id}'
        }
    
    # Add PII fields
    record['pii_fields'] = {
        'name': persona_data['name'],
        'email': persona_data['email'],
        'address': persona_data['address'],
        'phone': persona_data['phone'],
        'ssn_last4': persona_data['ssn_last4'],
        'dob': persona_data['dob']
    }
    
    return record


def generate_sql_insert(record: Dict[str, Any]) -> str:
    """Generate SQL INSERT statement for a record."""
    # Escape single quotes in JSON
    data_json = json.dumps(record['data'], default=decimal_default).replace("'", "''")
    pii_json = json.dumps(record['pii_fields'], default=decimal_default).replace("'", "''")
    email = record['email'].replace("'", "''")
    created_at = record['created_at'].strftime('%Y-%m-%d %H:%M:%S')
    
    sql = f"""INSERT INTO user_records (user_id, email, data, pii_fields, created_at, record_type)
VALUES ('{record['user_id']}', '{email}', '{data_json}'::jsonb, '{pii_json}'::jsonb, '{created_at}'::timestamp, '{record['record_type']}');"""
    
    return sql


def generate_seed_sql(output_file: str = 'database/aurora-seed-data.sql') -> None:
    """Generate SQL file with all seed data."""
    print(f"\nGenerating Aurora seed data SQL file: {output_file}")
    print(f"Generating {RECORDS_PER_PERSONA} records for each of {len(PERSONAS)} personas")
    print(f"Total records: {RECORDS_PER_PERSONA * len(PERSONAS)}")
    
    with open(output_file, 'w') as f:
        # Write header
        f.write("-- Aurora PostgreSQL Seed Data\n")
        f.write("-- Production IAM Patterns Demo\n")
        f.write("-- Requirements: 14.1, 14.5\n")
        f.write("--\n")
        f.write(f"-- Generated: {datetime.utcnow().isoformat()}\n")
        f.write(f"-- Personas: {len(PERSONAS)}\n")
        f.write(f"-- Records per persona: {RECORDS_PER_PERSONA}\n")
        f.write(f"-- Total records: {RECORDS_PER_PERSONA * len(PERSONAS)}\n")
        f.write("--\n\n")
        
        # Write BEGIN transaction
        f.write("BEGIN;\n\n")
        
        total_records = 0
        
        for persona_id, persona_data in PERSONAS.items():
            print(f"\nGenerating records for {persona_id} ({persona_data['name']})")
            
            f.write(f"-- Records for {persona_id} ({persona_data['name']})\n")
            f.write(f"-- Email: {persona_data['email']}\n\n")
            
            for record_index in range(1, RECORDS_PER_PERSONA + 1):
                record = generate_record(persona_id, record_index, persona_data)
                sql = generate_sql_insert(record)
                f.write(sql + "\n")
                
                if record_index % 10 == 0:
                    print(f"  Progress: {record_index}/{RECORDS_PER_PERSONA} records")
            
            f.write("\n")
            print(f"  ✓ Generated {RECORDS_PER_PERSONA} records for {persona_id}")
            total_records += RECORDS_PER_PERSONA
        
        # Write COMMIT transaction
        f.write("COMMIT;\n\n")
        
        # Write verification queries
        f.write("-- Verification queries\n")
        f.write("-- Run these to verify data was inserted correctly\n\n")
        f.write("SELECT user_id, COUNT(*) as record_count FROM user_records GROUP BY user_id ORDER BY user_id;\n\n")
        f.write("SELECT record_type, COUNT(*) as count FROM user_records GROUP BY record_type ORDER BY record_type;\n\n")
        f.write("SELECT COUNT(*) as total_records FROM user_records;\n\n")
        
        for persona_id in PERSONAS.keys():
            f.write(f"-- Sample records for {persona_id}\n")
            f.write(f"SELECT * FROM user_records WHERE user_id = '{persona_id}' LIMIT 5;\n\n")
    
    print(f"\n✓ Successfully generated {total_records} SQL INSERT statements")
    print(f"✓ SQL file saved to: {output_file}")


def generate_rds_data_api_script(output_file: str = 'database/aurora-seed-rds-data-api.py') -> None:
    """Generate Python script using RDS Data API to seed Aurora."""
    print(f"\nGenerating RDS Data API seed script: {output_file}")
    
    with open(output_file, 'w') as f:
        f.write("""#!/usr/bin/env python3
\"\"\"
Aurora Seed Data Script using RDS Data API

This script uses the RDS Data API to seed Aurora PostgreSQL with test data.
Requires boto3 and AWS credentials with rds-data:ExecuteStatement permission.

Usage:
    python database/aurora-seed-rds-data-api.py \\
        --cluster-arn <cluster-arn> \\
        --secret-arn <secret-arn> \\
        --database <database-name>
\"\"\"

import boto3
import sys

def seed_aurora_via_rds_data_api(cluster_arn: str, secret_arn: str, database: str):
    \"\"\"Seed Aurora using RDS Data API.\"\"\"
    print(f"Seeding Aurora database: {database}")
    print(f"Cluster ARN: {cluster_arn}")
    print(f"Secret ARN: {secret_arn}")
    
    rds_data = boto3.client('rds-data')
    
    # Read SQL file
    with open('database/aurora-seed-data.sql', 'r') as f:
        sql_content = f.read()
    
    # Split into individual statements (simple split on semicolon)
    statements = [s.strip() for s in sql_content.split(';') if s.strip() and not s.strip().startswith('--')]
    
    print(f"\\nExecuting {len(statements)} SQL statements...")
    
    for i, statement in enumerate(statements, 1):
        if i % 50 == 0:
            print(f"  Progress: {i}/{len(statements)} statements")
        
        try:
            rds_data.execute_statement(
                resourceArn=cluster_arn,
                secretArn=secret_arn,
                database=database,
                sql=statement
            )
        except Exception as e:
            print(f"\\n✗ Error executing statement {i}: {str(e)}")
            print(f"Statement: {statement[:100]}...")
            raise
    
    print(f"\\n✓ Successfully executed {len(statements)} SQL statements")
    
    # Verify data
    print("\\nVerifying data...")
    response = rds_data.execute_statement(
        resourceArn=cluster_arn,
        secretArn=secret_arn,
        database=database,
        sql="SELECT user_id, COUNT(*) as record_count FROM user_records GROUP BY user_id ORDER BY user_id"
    )
    
    print("\\nRecords per persona:")
    for record in response.get('records', []):
        user_id = record[0].get('stringValue', 'unknown')
        count = record[1].get('longValue', 0)
        print(f"  {user_id}: {count} records")

def main():
    if len(sys.argv) < 4:
        print("Usage: python aurora-seed-rds-data-api.py --cluster-arn <arn> --secret-arn <arn> --database <name>")
        sys.exit(1)
    
    cluster_arn = None
    secret_arn = None
    database = 'demo_db'
    
    for i, arg in enumerate(sys.argv):
        if arg == '--cluster-arn' and i + 1 < len(sys.argv):
            cluster_arn = sys.argv[i + 1]
        elif arg == '--secret-arn' and i + 1 < len(sys.argv):
            secret_arn = sys.argv[i + 1]
        elif arg == '--database' and i + 1 < len(sys.argv):
            database = sys.argv[i + 1]
    
    if not cluster_arn or not secret_arn:
        print("Error: --cluster-arn and --secret-arn are required")
        sys.exit(1)
    
    try:
        seed_aurora_via_rds_data_api(cluster_arn, secret_arn, database)
        print("\\n✓ Aurora seeding complete!")
    except Exception as e:
        print(f"\\n✗ Error: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
""")
    
    print(f"✓ RDS Data API script saved to: {output_file}")


def main():
    """Main execution function."""
    print("=" * 80)
    print("Aurora PostgreSQL Seed Data Generator - Production IAM Patterns Demo")
    print("=" * 80)
    
    try:
        # Generate SQL file
        generate_seed_sql()
        
        # Generate RDS Data API script
        generate_rds_data_api_script()
        
        print("\n" + "=" * 80)
        print("Summary:")
        print(f"  Personas: {len(PERSONAS)}")
        print(f"  Records per persona: {RECORDS_PER_PERSONA}")
        print(f"  Total records: {RECORDS_PER_PERSONA * len(PERSONAS)}")
        print(f"  Record types: {', '.join(RECORD_TYPES)}")
        print("\nPersonas:")
        for persona_id, persona_data in PERSONAS.items():
            print(f"  - {persona_id}: {persona_data['name']} ({persona_data['email']})")
        print("\nGenerated files:")
        print("  - database/aurora-seed-data.sql (SQL INSERT statements)")
        print("  - database/aurora-seed-rds-data-api.py (RDS Data API script)")
        print("\nExecution options:")
        print("  1. Using psql:")
        print("     psql -h <endpoint> -U <username> -d demo_db -f database/aurora-seed-data.sql")
        print("  2. Using RDS Data API:")
        print("     python database/aurora-seed-rds-data-api.py \\")
        print("       --cluster-arn <cluster-arn> \\")
        print("       --secret-arn <secret-arn> \\")
        print("       --database demo_db")
        print("=" * 80)
        
        print("\n✓ Aurora seed data generation complete!")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
