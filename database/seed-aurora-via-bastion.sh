#!/bin/bash
# Seed Aurora database via bastion host

BASTION_ID="i-079e0444fa76ccb6d"
AURORA_ENDPOINT="dev-demo-cluster.cluster-cehta3m5ibt8.us-east-1.rds.amazonaws.com"
DB_NAME="demo_db"
DB_USER="demo_admin"

echo "Uploading seed SQL file to bastion..."
aws ssm send-command \
  --instance-ids "$BASTION_ID" \
  --document-name "AWS-RunShellScript" \
  --parameters "commands=[\"cat > /tmp/aurora-seed.sql << 'EOFMARKER'
$(cat database/aurora-seed-data.sql)
EOFMARKER
\"]" \
  --output text \
  --query 'Command.CommandId'

sleep 3

echo "Executing seed SQL on Aurora..."
COMMAND_ID=$(aws ssm send-command \
  --instance-ids "$BASTION_ID" \
  --document-name "AWS-RunShellScript" \
  --parameters "commands=[\"PGPASSWORD=\$(aws secretsmanager get-secret-value --secret-id dev-demo-db-secret --query SecretString --output text | jq -r .password) psql -h $AURORA_ENDPOINT -U $DB_USER -d $DB_NAME -f /tmp/aurora-seed.sql\"]" \
  --output text \
  --query 'Command.CommandId')

echo "Command ID: $COMMAND_ID"
echo "Waiting for command to complete..."
sleep 5

aws ssm get-command-invocation \
  --command-id "$COMMAND_ID" \
  --instance-id "$BASTION_ID" \
  --query '[Status,StandardOutputContent,StandardErrorContent]' \
  --output text
