#!/bin/bash
# Generate RSA key pair for JWT signing and validation
# This script creates a private key for token generation and a public key for validation

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KEYS_DIR="${SCRIPT_DIR}/../keys"

# Create keys directory if it doesn't exist
mkdir -p "${KEYS_DIR}"

echo "Generating RSA key pair for JWT signing..."

# Generate private key (2048-bit RSA)
openssl genrsa -out "${KEYS_DIR}/jwt_private_key.pem" 2048

# Extract public key from private key
openssl rsa -in "${KEYS_DIR}/jwt_private_key.pem" -pubout -out "${KEYS_DIR}/jwt_public_key.pem"

echo "✓ Key pair generated successfully"
echo ""
echo "Private key: ${KEYS_DIR}/jwt_private_key.pem"
echo "Public key:  ${KEYS_DIR}/jwt_public_key.pem"
echo ""
echo "IMPORTANT:"
echo "- Store the private key securely (used for token generation)"
echo "- The public key will be deployed to Lambda (used for token validation)"
echo "- Add keys/ directory to .gitignore to prevent committing private keys"
echo ""

# Add keys directory to .gitignore if not already present
GITIGNORE_FILE="${SCRIPT_DIR}/../.gitignore"
if [ ! -f "${GITIGNORE_FILE}" ] || ! grep -q "^keys/" "${GITIGNORE_FILE}"; then
    echo "keys/" >> "${GITIGNORE_FILE}"
    echo "✓ Added keys/ to .gitignore"
fi

# Display public key for CloudFormation parameter
echo "Public key content (for CloudFormation JWT_PUBLIC_KEY parameter):"
echo "---"
cat "${KEYS_DIR}/jwt_public_key.pem"
echo "---"
