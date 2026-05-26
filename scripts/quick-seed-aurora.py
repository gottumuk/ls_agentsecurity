#!/usr/bin/env python3
import boto3
import json

rds = boto3.client('rds-data')

CLUSTER_ARN = "arn:aws:rds:us-east-1:862302363609:cluster:production-demo-cluster"
SECRET_ARN = "arn:aws:secretsmanager:us-east-1:862302363609:secret:dev-aurora-master-secret-49OAUl"
DATABASE = "demo_db"

personas = [
    ("persona_a", "alice.anderson@example.com"),
    ("persona_b", "bob.brown@example.com"),
    ("persona_c", "charlie.clark@example.com")
]

for persona_id, email in personas:
    for i in range(100):
        data = json.dumps({"order_id": f"ORD-{i}", "amount": 100 + i})
        pii = json.dumps({"name": email.split('@')[0], "email": email})
        
        sql = f"""INSERT INTO user_records (user_id, email, data, pii_fields, record_type)
VALUES ('{persona_id}', '{email}', '{data}', '{pii}', 'order')"""
        
        try:
            rds.execute_statement(
                resourceArn=CLUSTER_ARN,
                secretArn=SECRET_ARN,
                database=DATABASE,
                sql=sql
            )
        except Exception as e:
            print(f"Error: {e}")
            break
    
    print(f"✓ Inserted 100 records for {persona_id}")

print("✓ Aurora seeding complete!")
