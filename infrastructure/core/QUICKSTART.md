# Quick Start Guide

Get up and running with the core infrastructure in 5 minutes! ⚡

## 🚀 Prerequisites

Before you start, make sure you have:

```bash
# Check Node.js (need 18+)
node --version

# Check npm
npm --version

# Check Pulumi CLI
pulumi version

# Check AWS CLI
aws --version
```

Don't have these? See [SETUP.md](./SETUP.md) for detailed installation instructions.

## ⚡ 5-Minute Setup

### 1. Login to Pulumi Cloud
```bash
pulumi login
```
*Opens browser for authentication*

### 2. Configure AWS Credentials
```bash
# Option A: Configure AWS CLI
aws configure

# Option B: Use environment variables
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_REGION=us-east-1
```

### 3. Install Dependencies
```bash
cd infrastructure/core
npm install
```

### 4. Initialize Dev Stack
```bash
pulumi stack init dev
```

### 5. Configure Stack Tags (Optional)
```bash
pulumi stack tag set environment dev
pulumi stack tag set project core-infrastructure
pulumi stack tag set team platform
```

### 6. Preview Infrastructure
```bash
pulumi preview --stack dev
```

### 7. Deploy!
```bash
pulumi up --stack dev
```

Type `yes` when prompted. Wait ~5 minutes for deployment.

### 8. View Outputs
```bash
pulumi stack output --stack dev
```

You should see:
- VPC ID
- Public Subnet IDs
- Private Subnet IDs
- Environment name
- Region

## ✅ Verify Deployment

### Check in Pulumi Cloud
1. Go to https://app.pulumi.com
2. Navigate to your organization
3. Find `core-infrastructure` → `dev` stack
4. Verify resources are created

### Check in AWS Console
1. Go to AWS Console → VPC
2. Look for `dev-vpc`
3. Verify subnets, route tables, and internet gateway

### Check via CLI
```bash
# Get VPC ID
VPC_ID=$(pulumi stack output vpcId --stack dev)

# Describe VPC
aws ec2 describe-vpcs --vpc-ids $VPC_ID

# List subnets
aws ec2 describe-subnets --filters "Name=vpc-id,Values=$VPC_ID"
```

## 🎯 Common Commands

### View Stack Information
```bash
# Current stack info
pulumi stack

# List all stacks
pulumi stack ls

# View configuration
pulumi config
```

### Make Changes
```bash
# Edit code in src/
# Then preview changes
pulumi preview

# Apply changes
pulumi up
```

### View Logs
```bash
pulumi logs --follow
```

### Refresh State
```bash
pulumi refresh
```

### Destroy Everything
```bash
pulumi destroy
```

## 🔧 Using Make Commands

If you have `make` installed:

```bash
# Show all commands
make help

# Install dependencies
make install

# Build TypeScript
make build

# Preview dev environment
make preview-dev

# Deploy dev environment
make up-dev

# View outputs
make outputs-dev

# Destroy dev environment
make destroy-dev
```

## 🌟 Deploy to Other Environments

### Staging
```bash
pulumi stack init staging
pulumi up --stack staging
```

### Production
```bash
pulumi stack init prod
pulumi up --stack prod
```

## 💡 Quick Tips

### Switch Between Stacks
```bash
pulumi stack select dev
pulumi stack select staging
pulumi stack select prod
```

### View Cost Estimate
```bash
# Preview shows estimated costs
pulumi preview --stack dev
```

### Export Stack State
```bash
# Backup your state
pulumi stack export > backup.json
```

### Validate Before Deploy
```bash
npm run validate  # Lint + build
pulumi preview    # Check what will change
```

## 📊 What Gets Created?

### Development Environment
- ✅ 1 VPC (10.0.0.0/16)
- ✅ 2 Public Subnets
- ✅ 2 Private Subnets
- ✅ 1 Internet Gateway
- ✅ Route Tables
- ❌ No NAT Gateways (cost saving)

**Cost:** ~$0/month (just VPC, no NAT)

### Staging Environment
- ✅ 1 VPC (10.2.0.0/16)
- ✅ 2 Public Subnets
- ✅ 2 Private Subnets
- ✅ 1 Internet Gateway
- ✅ Route Tables
- ✅ 2 NAT Gateways

**Cost:** ~$64/month (2 NAT Gateways)

### Production Environment
- ✅ 1 VPC (10.1.0.0/16)
- ✅ 3 Public Subnets
- ✅ 3 Private Subnets
- ✅ 1 Internet Gateway
- ✅ Route Tables
- ✅ 3 NAT Gateways

**Cost:** ~$96/month (3 NAT Gateways)

## 🆘 Something Went Wrong?

### Build Errors
```bash
npm run clean
npm install
npm run build
```

### AWS Errors
```bash
aws sts get-caller-identity  # Verify credentials
aws configure                # Reconfigure if needed
```

### Pulumi Errors
```bash
pulumi refresh  # Sync state
pulumi cancel   # Cancel stuck operations
```

### Still Stuck?
See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for detailed solutions.

## 📚 Next Steps

Now that your infrastructure is deployed:

1. **Learn More:**
   - Read [README.md](./README.md) for full documentation
   - Review [ARCHITECTURE.md](./ARCHITECTURE.md) for design details
   - Check [SETUP.md](./SETUP.md) for advanced setup

2. **Customize:**
   - Modify `src/config.ts` for your needs
   - Add resources in `src/networking.ts`
   - Update stack configs in `Pulumi.*.yaml`

3. **Deploy More:**
   - Set up staging environment
   - Deploy to production
   - Create additional Pulumi projects that reference this VPC

4. **Integrate:**
   - Reference this stack from other projects:
   ```typescript
   const coreStack = new pulumi.StackReference("org/core-infrastructure/dev");
   const vpcId = coreStack.getOutput("vpcId");
   ```

## 🎉 Success!

You now have a production-ready VPC infrastructure deployed on AWS! 

**Stack Outputs:**
```bash
pulumi stack output --stack dev
```

**AWS Console:**
https://console.aws.amazon.com/vpc

**Pulumi Cloud:**
https://app.pulumi.com

---

**Need Help?**
- 📖 [Full Documentation](./README.md)
- 🔧 [Troubleshooting](./TROUBLESHOOTING.md)
- 💬 Slack: #platform-team
- 📧 Email: [email protected]

Happy coding! 🚀
