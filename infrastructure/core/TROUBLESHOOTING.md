# Troubleshooting Guide

This guide helps you resolve common issues when working with the core infrastructure Pulumi project.

## 🔍 Common Issues

### 1. Pulumi Command Not Found

**Symptom:**
```bash
pulumi: command not found
```

**Solution:**
```bash
# Install Pulumi CLI
curl -fsSL https://get.pulumi.com | sh

# Add to PATH
export PATH=$PATH:$HOME/.pulumi/bin

# Add to shell profile for persistence
echo 'export PATH=$PATH:$HOME/.pulumi/bin' >> ~/.bashrc
source ~/.bashrc
```

**Verification:**
```bash
pulumi version
```

---

### 2. AWS Credentials Not Found

**Symptom:**
```
error: unable to find credentials
error: error validating provider credentials: retrieving caller identity from STS: operation error STS
```

**Solution A - Configure AWS CLI:**
```bash
aws configure
# Enter:
# - AWS Access Key ID
# - AWS Secret Access Key
# - Default region (us-east-1)
# - Default output format (json)
```

**Solution B - Environment Variables:**
```bash
export AWS_ACCESS_KEY_ID=your_access_key_here
export AWS_SECRET_ACCESS_KEY=your_secret_key_here
export AWS_REGION=us-east-1
```

**Solution C - AWS Profile:**
```bash
# Use named profile
export AWS_PROFILE=your-profile-name
```

**Verification:**
```bash
aws sts get-caller-identity
```

---

### 3. Stack Already Exists

**Symptom:**
```
error: stack 'dev' already exists
```

**Solution:**
```bash
# List existing stacks
pulumi stack ls

# Select the existing stack instead
pulumi stack select dev
```

**Alternative - Remove and Recreate:**
```bash
# ⚠️ WARNING: This removes all stack state
pulumi stack rm dev --yes
pulumi stack init dev
```

---

### 4. TypeScript Compilation Errors

**Symptom:**
```
error TS2304: Cannot find name 'xxx'
error TS2307: Cannot find module '@pulumi/aws'
```

**Solution:**
```bash
# Clean and reinstall
npm run clean
rm -rf node_modules package-lock.json
npm install

# Rebuild
npm run build
```

**Check TypeScript Version:**
```bash
npx tsc --version
# Should be 5.x or higher
```

---

### 5. Pulumi Backend/State Issues

**Symptom:**
```
error: could not load plugin pulumi-resource-aws
error: failed to load checkpoint
```

**Solution A - Refresh Stack:**
```bash
pulumi stack select dev
pulumi refresh
```

**Solution B - Clear Local Cache:**
```bash
rm -rf ~/.pulumi/plugins
pulumi plugin install
```

**Solution C - Re-login to Pulumi:**
```bash
pulumi logout
pulumi login
```

---

### 6. Resource Already Exists in AWS

**Symptom:**
```
error: A resource with the given identifier already exists
error: VpcAlreadyExists: The VPC 'vpc-xxxxx' already exists
```

**Solution A - Import Existing Resource:**
```bash
# Import the existing resource
pulumi import aws:ec2/vpc:Vpc dev-vpc vpc-xxxxx
```

**Solution B - Refresh and Retry:**
```bash
pulumi refresh --stack dev
pulumi up --stack dev
```

**Solution C - Remove from AWS Console:**
```bash
# ⚠️ WARNING: This deletes the resource
# Manually delete from AWS Console or CLI
aws ec2 delete-vpc --vpc-id vpc-xxxxx
```

---

### 7. Pulumi Preview/Up Hangs

**Symptom:**
- Command hangs indefinitely
- No progress or output

**Solution:**
```bash
# Cancel with Ctrl+C
# Check for stuck resources
pulumi stack --show-urns

# Cancel any pending operations
pulumi cancel

# Try with verbose logging
pulumi up --stack dev -v=9
```

---

### 8. CIDR Block Conflicts

**Symptom:**
```
error: InvalidVpcCidr: The CIDR block conflicts with existing CIDR blocks
```

**Solution:**
```bash
# Check existing VPCs
aws ec2 describe-vpcs

# Modify CIDR in config
# Edit Pulumi.dev.yaml and change vpcCidr
```

---

### 9. Insufficient IAM Permissions

**Symptom:**
```
error: AccessDenied: User is not authorized to perform: ec2:CreateVpc
error: UnauthorizedOperation
```

**Solution:**
```bash
# Check current IAM permissions
aws sts get-caller-identity

# Required IAM permissions:
# - ec2:CreateVpc
# - ec2:CreateSubnet
# - ec2:CreateInternetGateway
# - ec2:CreateNatGateway
# - ec2:AllocateAddress
# - ec2:CreateRouteTable
# - ec2:CreateRoute
# And many more...
```

**Required IAM Policy:**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:*",
        "elasticloadbalancing:*",
        "cloudwatch:*",
        "logs:*"
      ],
      "Resource": "*"
    }
  ]
}
```

---

### 10. NAT Gateway Creation Fails

**Symptom:**
```
error: error creating NAT Gateway: InsufficientFreeAddressesInSubnet
```

**Solution:**
```bash
# Ensure public subnet has available IPs
# Check subnet CIDR allocation in Pulumi.yaml

# Verify subnet has available addresses
aws ec2 describe-subnets --subnet-ids subnet-xxxxx
```

---

### 11. Node.js Version Mismatch

**Symptom:**
```
error: Node.js version 16.x is not supported
```

**Solution:**
```bash
# Check Node version
node --version

# Install Node 18+ using nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 18
nvm use 18
nvm alias default 18
```

---

### 12. Dependency Installation Fails

**Symptom:**
```
npm ERR! code ERESOLVE
npm ERR! ERESOLVE unable to resolve dependency tree
```

**Solution:**
```bash
# Clear npm cache
npm cache clean --force

# Remove node_modules and lock file
rm -rf node_modules package-lock.json

# Reinstall with legacy peer deps
npm install --legacy-peer-deps

# Or use --force
npm install --force
```

---

### 13. Stack Configuration Missing

**Symptom:**
```
error: Missing required configuration variable 'core-infrastructure:environment'
```

**Solution:**
```bash
# Check configuration
pulumi config --stack dev

# Set missing configuration
pulumi config set environment dev --stack dev
pulumi config set vpcCidr 10.0.0.0/16 --stack dev
pulumi config set enableNatGateway false --stack dev
pulumi config set availabilityZones 2 --stack dev
```

---

### 14. Pulumi Secret Decryption Fails

**Symptom:**
```
error: failed to decrypt secret
error: decryption error
```

**Solution:**
```bash
# Re-encrypt with current key
pulumi config refresh --stack dev

# Or set secret again
pulumi config set --secret mySecret newValue --stack dev
```

---

### 15. Rate Limiting from AWS

**Symptom:**
```
error: RequestLimitExceeded: Request rate limit exceeded
```

**Solution:**
```bash
# Add delays between operations
# Or use --parallelism flag

pulumi up --stack dev --parallelism 1

# Wait and retry
sleep 60
pulumi up --stack dev
```

---

## 🔧 Debugging Commands

### View Stack Information
```bash
pulumi stack --stack dev
pulumi stack output --stack dev
pulumi stack history --stack dev
```

### View Detailed Logs
```bash
pulumi logs --stack dev
pulumi logs --stack dev --follow
```

### View Resource Details
```bash
pulumi stack --show-urns --stack dev
pulumi stack export --stack dev > stack-state.json
```

### Force Refresh State
```bash
pulumi refresh --stack dev --yes
```

### Cancel Pending Operations
```bash
pulumi cancel --stack dev
```

---

## 🧪 Validation Commands

### Validate TypeScript
```bash
npm run build
npm run lint
npm run format:check
```

### Validate Pulumi Configuration
```bash
pulumi config --stack dev
pulumi preview --stack dev
```

### Validate AWS Resources
```bash
# Check VPC
aws ec2 describe-vpcs --filters "Name=tag:Environment,Values=dev"

# Check Subnets
aws ec2 describe-subnets --filters "Name=tag:Environment,Values=dev"

# Check Internet Gateways
aws ec2 describe-internet-gateways --filters "Name=tag:Environment,Values=dev"

# Check NAT Gateways
aws ec2 describe-nat-gateways --filter "Name=tag:Environment,Values=dev"
```

---

## 📊 Health Check Procedures

### 1. Quick Health Check
```bash
cd infrastructure/core
make validate          # Build and lint
pulumi preview --stack dev  # Check for drift
```

### 2. Full Stack Audit
```bash
# Export stack state
pulumi stack export --stack dev > state-backup.json

# Compare with AWS
pulumi refresh --stack dev

# Check for manual changes
pulumi preview --stack dev --diff
```

### 3. Resource Verification
```bash
# Get VPC ID from Pulumi
VPC_ID=$(pulumi stack output vpcId --stack dev)

# Verify in AWS
aws ec2 describe-vpcs --vpc-ids $VPC_ID

# Check all related resources
aws ec2 describe-route-tables --filters "Name=vpc-id,Values=$VPC_ID"
aws ec2 describe-security-groups --filters "Name=vpc-id,Values=$VPC_ID"
```

---

## 🚨 Emergency Procedures

### Complete Stack Recovery
```bash
# 1. Export current state (if possible)
pulumi stack export --stack dev > emergency-backup.json

# 2. Destroy and recreate
pulumi destroy --stack dev --yes
pulumi up --stack dev --yes

# 3. If state is corrupted, import from backup
pulumi stack import --stack dev < emergency-backup.json
```

### Remove Orphaned Resources
```bash
# List all resources
pulumi stack --show-urns --stack dev

# Delete specific resource
pulumi state delete 'urn:pulumi:dev::core-infrastructure::aws:ec2/vpc:Vpc::dev-vpc'
```

### Reset Everything
```bash
# ⚠️ DANGER: This destroys everything!
pulumi destroy --stack dev --yes
pulumi stack rm dev --yes
pulumi stack init dev
```

---

## 📞 Getting Help

### Documentation
- [Pulumi Docs](https://www.pulumi.com/docs/)
- [AWS Docs](https://docs.aws.amazon.com/)
- [Project README](./README.md)
- [Setup Guide](./SETUP.md)

### Community
- [Pulumi Community Slack](https://slack.pulumi.com/)
- [Pulumi GitHub Issues](https://github.com/pulumi/pulumi/issues)
- [AWS Forums](https://forums.aws.amazon.com/)

### Support Channels
- Platform Team Slack: #platform-team
- Infrastructure Lead: [email protected]
- On-call: Check PagerDuty

---

## 📝 Reporting Issues

When reporting issues, include:

1. **Command that failed:**
   ```bash
   pulumi up --stack dev
   ```

2. **Full error message:**
   ```
   error: exact error text here
   ```

3. **Environment information:**
   ```bash
   pulumi version
   node --version
   npm --version
   aws --version
   cat Pulumi.yaml
   ```

4. **Stack information:**
   ```bash
   pulumi stack --stack dev
   pulumi config --stack dev
   ```

5. **Recent changes:**
   - What did you change?
   - When did it last work?
   - What commands did you run?

---

**Last Updated:** 2025-11-29
**Maintained By:** Platform Team
