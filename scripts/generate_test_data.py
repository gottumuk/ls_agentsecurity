#!/usr/bin/env python3
"""
Test Data Generation Script

This script populates DynamoDB and Aurora with multi-user test data including
PII fields for demonstration purposes.

Requirements: 1.4 - Generate at least 100 records across 10 different users
"""

import boto3
import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
from decimal import Decimal

# Configuration
DYNAMODB_TABLE_NAME = 'demo-user-records'
NUM_USERS = 10
RECORDS_PER_USER = 10  # 10 users * 10 records = 100 total records

# Sample data for generating realistic PII
FIRST_NAMES = [
    'Alice', 'Bob', 'Charlie', 'Diana', 'Edward', 'Fiona', 'George', 'Hannah',
    'Isaac', 'Julia', 'Kevin', 'Laura', 'Michael', 'Nancy', 'Oliver', 'Patricia'
]

LAST_NAMES = [
    'Anderson', 'Brown', 'Clark', 'Davis', 'Evans', 'Foster', 'Garcia', 'Harris',
    'Johnson', 'King', 'Lee', 'Martinez', 'Nelson', 'O\'Brien', 'Parker', 'Quinn'
]

STREET_NAMES = [
    'Main St', 'Oak Ave', 'Maple Dr', 'Cedar Ln', 'Pine Rd', 'Elm St',
    'Washington Blvd', 'Park Ave', 'Lake Dr', 'Hill Rd'
]

CITIES = [
    'Seattle', 'Portland', 'San Francisco', 'Los Angeles', 'Denver', 'Austin',
    'Chicago', 'New York', 'Boston', 'Miami'
]

STATES = ['WA', 'OR', 'CA', 'CO', 'TX', 'IL', 'NY', 'MA', 'FL']

PRODUCTS = [
    'Widget', 'Gadget', 'Doohickey', 'Thingamajig', 'Whatchamacallit',
    'Gizmo', 'Contraption', 'Device', 'Tool', 'Apparatus'
]

RECORD_TYPES = ['order', 'profile', 'transaction', 'activity', 'preference']


def generate_user_data(user_index: int) -> Dict[str, Any]:
    """Generate user profile data with PII."""
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)
    
    return {
        'user_id': f'user_{user_index:03d}',
        'first_name': first_name,
        'last_name': last_name,
        'email': f'{first_name.lower()}.{last_name.lower()}@example.com',
        'phone': f'+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}',
        'address': {
            'street': f'{random.randint(100, 9999)} {random.choice(STREET_NAMES)}',
            'city': random.choice(CITIES),
            'state': random.choice(STATES),
            'zip': f'{random.randint(10000, 99999)}'
        },
        'ssn_last4': f'{random.randint(1000, 9999)}',  # Last 4 digits of SSN
        'date_of_birth': f'{random.randint(1950, 2000)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}'
    }


def generate_record(user_id: str, record_index: int, user_data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a single record for a user."""
    record_type = random.choice(RECORD_TYPES)
    
    # Base record structure
    record = {
        'user_id': user_id,
        'record_id': f'rec_{user_id}_{record_index:04d}',
        'record_type': record_type,
        'created_at': int((datetime.utcnow() - timedelta(days=random.randint(0, 365))).timestamp()),
    }
    
    # Add type-specific data
    if record_type == 'order':
        record['data'] = {
            'order_id': f'ORD-{random.randint(10000, 99999)}',
            'product': random.choice(PRODUCTS),
            'quantity': random.randint(1, 10),
            'total': Decimal(str(round(random.uniform(10.0, 500.0), 2))),
            'status': random.choice(['pending', 'shipped', 'delivered', 'cancelled'])
        }
    elif record_type == 'profile':
        record['data'] = {
            'preferences': {
                'newsletter': random.choice([True, False]),
                'notifications': random.choice([True, False]),
                'theme': random.choice(['light', 'dark', 'auto'])
            },
            'account_status': random.choice(['active', 'inactive', 'suspended'])
        }
    elif record_type == 'transaction':
        record['data'] = {
            'transaction_id': f'TXN-{random.randint(100000, 999999)}',
            'amount': Decimal(str(round(random.uniform(5.0, 1000.0), 2))),
            'currency': 'USD',
            'type': random.choice(['purchase', 'refund', 'credit']),
            'merchant': random.choice(['Amazon', 'Walmart', 'Target', 'Best Buy'])
        }
    elif record_type == 'activity':
        record['data'] = {
            'activity_type': random.choice(['login', 'logout', 'view', 'click', 'search']),
            'ip_address': f'{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}',
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
            'session_id': f'sess_{random.randint(100000, 999999)}'
        }
    else:  # preference
        record['data'] = {
            'category': random.choice(['electronics', 'clothing', 'books', 'food', 'sports']),
            'rating': random.randint(1, 5),
            'favorite': random.choice([True, False])
        }
    
    # Add PII fields (Requirements: 1.4 - Include PII for demonstration)
    record['pii_fields'] = {
        'name': f"{user_data['first_name']} {user_data['last_name']}",
        'email': user_data['email'],
        'address': f"{user_data['address']['street']}, {user_data['address']['city']}, {user_data['address']['state']} {user_data['address']['zip']}",
        'phone': user_data['phone']
    }
    
    return record


def populate_dynamodb(records: List[Dict[str, Any]]) -> None:
    """Populate DynamoDB table with test records."""
    print(f"\nPopulating DynamoDB table: {DYNAMODB_TABLE_NAME}")
    
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(DYNAMODB_TABLE_NAME)
    
    # Batch write records
    with table.batch_writer() as batch:
        for record in records:
            batch.put_item(Item=record)
            print(f"  Added record: {record['record_id']} for {record['user_id']}")
    
    print(f"✓ Successfully added {len(records)} records to DynamoDB")


def populate_aurora(records: List[Dict[str, Any]], aurora_config: Dict[str, str]) -> None:
    """Populate Aurora PostgreSQL with test records."""
    print(f"\nPopulating Aurora database: {aurora_config.get('database', 'demo_db')}")
    
    # Note: This requires psycopg2 library and Aurora connection details
    # For the demo, we'll provide the SQL statements that would be executed
    
    # Convert Decimal to float for JSON serialization
    def decimal_default(obj):
        if isinstance(obj, Decimal):
            return float(obj)
        raise TypeError
    
    print("SQL statements to execute:")
    print("=" * 80)
    
    for record in records:
        # Convert record to SQL INSERT statement
        sql = f"""
INSERT INTO user_records (user_id, record_id, email, data, pii_fields, created_at, record_type)
VALUES (
    '{record['user_id']}',
    '{record['record_id']}',
    '{record['pii_fields']['email']}',
    '{json.dumps(record['data'], default=decimal_default)}'::jsonb,
    '{json.dumps(record['pii_fields'], default=decimal_default)}'::jsonb,
    to_timestamp({record['created_at']}),
    '{record['record_type']}'
);
"""
        print(sql)
    
    print("=" * 80)
    print(f"✓ Generated {len(records)} SQL INSERT statements for Aurora")
    print("\nNote: Execute these statements against your Aurora cluster using psql or RDS Data API")


def generate_all_test_data() -> List[Dict[str, Any]]:
    """Generate all test data for all users."""
    print(f"Generating test data for {NUM_USERS} users with {RECORDS_PER_USER} records each")
    print(f"Total records: {NUM_USERS * RECORDS_PER_USER}")
    
    all_records = []
    
    for user_index in range(1, NUM_USERS + 1):
        # Generate user profile
        user_data = generate_user_data(user_index)
        user_id = user_data['user_id']
        
        print(f"\nGenerating records for {user_id} ({user_data['first_name']} {user_data['last_name']})")
        
        # Generate records for this user
        for record_index in range(1, RECORDS_PER_USER + 1):
            record = generate_record(user_id, record_index, user_data)
            all_records.append(record)
    
    return all_records


def save_test_data_to_file(records: List[Dict[str, Any]], filename: str = 'test_data.json') -> None:
    """Save generated test data to JSON file for reference."""
    # Convert Decimal to float for JSON serialization
    def decimal_default(obj):
        if isinstance(obj, Decimal):
            return float(obj)
        raise TypeError
    
    with open(filename, 'w') as f:
        json.dump(records, f, indent=2, default=decimal_default)
    print(f"\n✓ Saved test data to {filename}")


def main():
    """Main execution function."""
    print("=" * 80)
    print("AI Agent Database Security Demo - Test Data Generator")
    print("=" * 80)
    
    # Generate test data
    records = generate_all_test_data()
    
    # Save to file for reference
    save_test_data_to_file(records)
    
    # Populate DynamoDB
    try:
        populate_dynamodb(records)
    except Exception as e:
        print(f"\n✗ Error populating DynamoDB: {str(e)}")
        print("Make sure the DynamoDB table exists and AWS credentials are configured")
    
    # Generate Aurora SQL statements
    aurora_config = {
        'database': 'demo_db',
        'endpoint': 'demo-cluster.cluster-xxx.us-east-1.rds.amazonaws.com'
    }
    populate_aurora(records, aurora_config)
    
    # Print summary
    print("\n" + "=" * 80)
    print("Summary:")
    print(f"  Total users: {NUM_USERS}")
    print(f"  Records per user: {RECORDS_PER_USER}")
    print(f"  Total records: {len(records)}")
    print(f"  Record types: {', '.join(RECORD_TYPES)}")
    print("\nPII fields included in each record:")
    print("  - Full name")
    print("  - Email address")
    print("  - Physical address")
    print("  - Phone number")
    print("=" * 80)


if __name__ == '__main__':
    main()
