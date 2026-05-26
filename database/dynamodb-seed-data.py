#!/usr/bin/env python3
"""
DynamoDB Seed Data Script for Production IAM Patterns Demo

This script seeds DynamoDB with test data for 3 personas:
- persona_a (Alice): 100 records with order and profile data
- persona_b (Bob): 100 records with different products and PII
- persona_c (Charlie): 100 records with sensitive financial data

Requirements: 14.1, 14.5
"""

import boto3
import json
import random
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, Any, List

# Configuration
DYNAMODB_TABLE_NAME = 'production-demo-user-records'
RECORDS_PER_PERSONA = 100

# Persona definitions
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


def generate_record(persona_id: str, record_index: int, persona_data: Dict[str, str]) -> Dict[str, Any]:
    """Generate a single record for a persona."""
    record_type = random.choice(RECORD_TYPES)
    
    # Base record structure
    record = {
        'user_id': persona_id,
        'record_id': f'{persona_id}_rec_{record_index:04d}',
        'record_type': record_type,
        'created_at': int((datetime.utcnow() - timedelta(days=random.randint(0, 365))).timestamp()),
    }
    
    # Add type-specific data
    if record_type == 'order':
        record['data'] = {
            'order_id': f'ORD-{random.randint(10000, 99999)}',
            'product': random.choice(PRODUCTS),
            'quantity': random.randint(1, 5),
            'total': Decimal(str(round(random.uniform(50.0, 2000.0), 2))),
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
        amount = Decimal(str(round(random.uniform(100.0, 5000.0), 2))) if persona_id == 'persona_c' else Decimal(str(round(random.uniform(10.0, 500.0), 2)))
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
    
    # Add email field at top level for indexing
    record['email'] = persona_data['email']
    
    return record


def seed_dynamodb(table_name: str, dry_run: bool = False) -> None:
    """Seed DynamoDB table with test data for all personas."""
    print(f"\n{'[DRY RUN] ' if dry_run else ''}Seeding DynamoDB table: {table_name}")
    print(f"Generating {RECORDS_PER_PERSONA} records for each of {len(PERSONAS)} personas")
    print(f"Total records: {RECORDS_PER_PERSONA * len(PERSONAS)}")
    
    if not dry_run:
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(table_name)
    
    total_records = 0
    
    for persona_id, persona_data in PERSONAS.items():
        print(f"\n{'[DRY RUN] ' if dry_run else ''}Generating records for {persona_id} ({persona_data['name']})")
        
        records = []
        for record_index in range(1, RECORDS_PER_PERSONA + 1):
            record = generate_record(persona_id, record_index, persona_data)
            records.append(record)
        
        if dry_run:
            # Just show sample records
            print(f"  Sample record 1: {json.dumps(records[0], indent=2, default=str)}")
            print(f"  ... ({len(records)} total records)")
        else:
            # Batch write records to DynamoDB
            with table.batch_writer() as batch:
                for record in records:
                    batch.put_item(Item=record)
                    if record_index % 10 == 0:
                        print(f"  Progress: {record_index}/{RECORDS_PER_PERSONA} records")
            
            print(f"  ✓ Added {len(records)} records for {persona_id}")
        
        total_records += len(records)
    
    print(f"\n{'[DRY RUN] ' if dry_run else ''}✓ Successfully {'generated' if dry_run else 'added'} {total_records} records to DynamoDB")
    
    if not dry_run:
        # Verify records were added
        print("\nVerifying records...")
        for persona_id in PERSONAS.keys():
            response = table.query(
                KeyConditionExpression='user_id = :uid',
                ExpressionAttributeValues={':uid': persona_id},
                Select='COUNT'
            )
            count = response['Count']
            print(f"  {persona_id}: {count} records")


def main():
    """Main execution function."""
    print("=" * 80)
    print("DynamoDB Seed Data Script - Production IAM Patterns Demo")
    print("=" * 80)
    
    # Parse command line arguments
    dry_run = '--dry-run' in sys.argv
    table_name = DYNAMODB_TABLE_NAME
    
    # Check for custom table name
    for arg in sys.argv:
        if arg.startswith('--table='):
            table_name = arg.split('=')[1]
    
    if dry_run:
        print("\n⚠️  DRY RUN MODE - No data will be written to DynamoDB")
    
    try:
        seed_dynamodb(table_name, dry_run)
        
        print("\n" + "=" * 80)
        print("Summary:")
        print(f"  Table: {table_name}")
        print(f"  Personas: {len(PERSONAS)}")
        print(f"  Records per persona: {RECORDS_PER_PERSONA}")
        print(f"  Total records: {RECORDS_PER_PERSONA * len(PERSONAS)}")
        print(f"  Record types: {', '.join(RECORD_TYPES)}")
        print("\nPersonas:")
        for persona_id, persona_data in PERSONAS.items():
            print(f"  - {persona_id}: {persona_data['name']} ({persona_data['email']})")
        print("\nPII fields included in each record:")
        print("  - Full name")
        print("  - Email address")
        print("  - Physical address")
        print("  - Phone number")
        print("  - SSN last 4 digits")
        print("  - Date of birth")
        print("=" * 80)
        
        if not dry_run:
            print("\n✓ DynamoDB seeding complete!")
            print("\nNext steps:")
            print("  1. Run seed script for Aurora: python database/aurora-seed-data.py")
            print("  2. Test IAM session tag enforcement")
            print("  3. Test RLS session variable enforcement")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
