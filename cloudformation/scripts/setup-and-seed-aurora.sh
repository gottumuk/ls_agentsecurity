#!/bin/bash
# Complete Aurora setup: schema + RLS + seed data

set -e

BASTION_ID="i-079e0444fa76ccb6d"
AURORA_ENDPOINT="dev-demo-cluster.cluster-cehta3m5ibt8.us-east-1.rds.amazonaws.com"
DB_NAME="demo_db"
DB_USER="demo_admin"
SECRET_ARN="arn:aws:secretsmanager:us-east-1:862302363609:secret:dev-aurora-master-secret-49OAUl"
REGION="us-east-1"

echo "========================================="
echo "Aurora Database Complete Setup"
echo "========================================="
echo ""

echo "Step 1: Running schema and RLS setup..."
SETUP_CMD_ID=$(aws ssm send-command \
  --instance-ids "$BASTION_ID" \
  --document-name "AWS-RunShellScript" \
  --parameters 'commands=["#!/bin/bash
set -e
cd /home/ec2-user/database-setup
./setup.sh
"]' \
  --region "$REGION" \
  --output text \
  --query 'Command.CommandId')

echo "Setup command ID: $SETUP_CMD_ID"
echo "Waiting for setup to complete..."
sleep 10

aws ssm get-command-invocation \
  --command-id "$SETUP_CMD_ID" \
  --instance-id "$BASTION_ID" \
  --region "$REGION" \
  --query '[Status,StandardOutputContent]' \
  --output text

echo ""
echo "Step 2: Creating temporary S3 bucket for seed data..."
BUCKET_NAME="aurora-seed-temp-$(date +%s)"
aws s3 mb "s3://${BUCKET_NAME}" --region "$REGION"

echo "Step 3: Uploading SQL file to S3..."
aws s3 cp database/aurora-seed-data.sql "s3://${BUCKET_NAME}/aurora-seed.sql" --region "$REGION"

echo "Step 4: Downloading SQL file to bastion..."
DOWNLOAD_CMD_ID=$(aws ssm send-command \
  --instance-ids "$BASTION_ID" \
  --document-name "AWS-RunShellScript" \
  --parameters "commands=[\"
aws s3 cp s3://${BUCKET_NAME}/aurora-seed.sql /tmp/aurora-seed.sql
echo 'File downloaded successfully'
ls -lh /tmp/aurora-seed.sql
\"]" \
  --region "$REGION" \
  --output text \
  --query 'Command.CommandId')

echo "Download command ID: $DOWNLOAD_CMD_ID"
echo "Waiting for download to complete..."
sleep 5

aws ssm get-command-invocation \
  --command-id "$DOWNLOAD_CMD_ID" \
  --instance-id "$BASTION_ID" \
  --region "$REGION" \
  --query '[Status,StandardOutputContent]' \
  --output text

echo ""
echo "Step 5: Executing seed SQL on Aurora..."
EXEC_CMD_ID=$(aws ssm send-command \
  --instance-ids "$BASTION_ID" \
  --document-name "AWS-RunShellScript" \
  --parameters 'commands=["#!/bin/bash
set -e
DB_PASSWORD=$(aws secretsmanager get-secret-value --secret-id '"$SECRET_ARN"' --region '"$REGION"' --query SecretString --output text | jq -r .password)
echo \"Executing SQL file...\"
PGPASSWORD=$DB_PASSWORD psql -h '"$AURORA_ENDPOINT"' -U '"$DB_USER"' -d '"$DB_NAME"' -f /tmp/aurora-seed.sql
echo \"\"
echo \"Verifying data...\"
PGPASSWORD=$DB_PASSWORD psql -h '"$AURORA_ENDPOINT"' -U '"$DB_USER"' -d '"$DB_NAME"' -c \"SELECT user_id, COUNT(*) as record_count FROM user_records GROUP BY user_id ORDER BY user_id;\"
rm -f /tmp/aurora-seed.sql
echo \"Cleanup complete\"
"]' \
  --region "$REGION" \
  --output text \
  --query 'Command.CommandId')

echo "Execution command ID: $EXEC_CMD_ID"
echo "Waiting for execution to complete..."
sleep 15

echo ""
echo "Execution results:"
aws ssm get-command-invocation \
  --command-id "$EXEC_CMD_ID" \
  --instance-id "$BASTION_ID" \
  --region "$REGION" \
  --query '[Status,StandardOutputContent,StandardErrorContent]' \
  --output text

echo ""
echo "Step 6: Cleaning up S3 bucket..."
aws s3 rm "s3://${BUCKET_NAME}/aurora-seed.sql" --region "$REGION"
aws s3 rb "s3://${BUCKET_NAME}" --region "$REGION"

echo ""
echo "========================================="
echo "✓ Aurora setup and seeding complete!"
echo "========================================="
