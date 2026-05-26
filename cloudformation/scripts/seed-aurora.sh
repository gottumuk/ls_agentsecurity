#!/bin/bash
# Seed Aurora database via bastion host using SSM
# Uploads SQL file to S3, then executes it on bastion

set -e

BASTION_ID="i-079e0444fa76ccb6d"
AURORA_ENDPOINT="dev-demo-cluster.cluster-cehta3m5ibt8.us-east-1.rds.amazonaws.com"
DB_NAME="demo_db"
DB_USER="demo_admin"
SECRET_ARN="arn:aws:secretsmanager:us-east-1:862302363609:secret:dev-aurora-master-secret-49OAUl"
REGION="us-east-1"

# Create a temporary S3 bucket for the SQL file
BUCKET_NAME="aurora-seed-temp-$(date +%s)"
SQL_FILE="database/aurora-seed-data.sql"

echo "Step 1: Creating temporary S3 bucket..."
aws s3 mb "s3://${BUCKET_NAME}" --region "$REGION"

echo "Step 2: Uploading SQL file to S3..."
aws s3 cp "$SQL_FILE" "s3://${BUCKET_NAME}/aurora-seed.sql" --region "$REGION"

echo "Step 3: Downloading SQL file to bastion..."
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

# Check download status
aws ssm get-command-invocation \
  --command-id "$DOWNLOAD_CMD_ID" \
  --instance-id "$BASTION_ID" \
  --region "$REGION" \
  --query '[Status,StandardOutputContent,StandardErrorContent]' \
  --output text

echo ""
echo "Step 4: Executing seed SQL on Aurora..."

# Execute the SQL file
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

# Check execution status and output
echo ""
echo "Execution results:"
aws ssm get-command-invocation \
  --command-id "$EXEC_CMD_ID" \
  --instance-id "$BASTION_ID" \
  --region "$REGION" \
  --query '[Status,StandardOutputContent,StandardErrorContent]' \
  --output text

echo ""
echo "Step 5: Cleaning up S3 bucket..."
aws s3 rm "s3://${BUCKET_NAME}/aurora-seed.sql" --region "$REGION"
aws s3 rb "s3://${BUCKET_NAME}" --region "$REGION"

echo ""
echo "✓ Aurora seeding complete!"
