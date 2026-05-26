#!/bin/bash
# Create Aurora application user for RLS enforcement via CloudFormation Custom Resource approach

CLUSTER_ARN="arn:aws:rds:us-east-1:862302363609:cluster:production-demo-cluster"
MASTER_SECRET_ARN="arn:aws:secretsmanager:us-east-1:862302363609:secret:dev-aurora-master-secret-49OAUl"
APP_USER_SECRET_ARN="arn:aws:secretsmanager:us-east-1:862302363609:secret:dev-aurora-app-user-secret-DCKrVO"
DATABASE="demo_db"

# Get app user password
APP_PASSWORD=$(aws secretsmanager get-secret-value --secret-id "$APP_USER_SECRET_ARN" --query SecretString --output text | python3 -c "import sys, json; print(json.load(sys.stdin)['password'])")

echo "Creating app_user role and demo_app_user..."

# Create role and user in a single transaction
aws rds-data execute-statement \
  --resource-arn "$CLUSTER_ARN" \
  --secret-arn "$MASTER_SECRET_ARN" \
  --database "$DATABASE" \
  --sql "DO \$\$ BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_user') THEN CREATE ROLE app_user; END IF; END \$\$;"

aws rds-data execute-statement \
  --resource-arn "$CLUSTER_ARN" \
  --secret-arn "$MASTER_SECRET_ARN" \
  --database "$DATABASE" \
  --sql "GRANT SELECT, INSERT, UPDATE, DELETE ON user_records TO app_user;"

aws rds-data execute-statement \
  --resource-arn "$CLUSTER_ARN" \
  --secret-arn "$MASTER_SECRET_ARN" \
  --database "$DATABASE" \
  --sql "GRANT USAGE, SELECT ON SEQUENCE user_records_record_id_seq TO app_user;"

# Create user with password using dollar quoting
aws rds-data execute-statement \
  --resource-arn "$CLUSTER_ARN" \
  --secret-arn "$MASTER_SECRET_ARN" \
  --database "$DATABASE" \
  --sql "DO \$\$ BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'demo_app_user') THEN EXECUTE format('CREATE USER demo_app_user WITH PASSWORD %L', '$APP_PASSWORD'); ELSE EXECUTE format('ALTER USER demo_app_user WITH PASSWORD %L', '$APP_PASSWORD'); END IF; END \$\$;"

aws rds-data execute-statement \
  --resource-arn "$CLUSTER_ARN" \
  --secret-arn "$MASTER_SECRET_ARN" \
  --database "$DATABASE" \
  --sql "GRANT app_user TO demo_app_user;"

echo "✓ App user created successfully!"
echo "✓ Lambda will now use demo_app_user for RLS-enforced queries"
