# Setup Guide for Core Infrastructure

This guide walks you through the complete setup process for the core infrastructure Pulumi project.

## 📋 Prerequisites Checklist

Before you begin, ensure you have:

- [ ] Node.js 18+ installed (`node --version`)
- [ ] npm installed (`npm --version`)
- [ ] Pulumi CLI installed (`pulumi version`)
- [ ] AWS CLI installed and configured (`aws configure`)
- [ ] Pulumi Cloud account (sign up at https://app.pulumi.com)
- [ ] AWS credentials with appropriate permissions

## 🔧 Step-by-Step Setup

### Step 1: Install Pulumi CLI

If you haven't installed Pulumi yet:

```bash
# macOS/Linux
curl -fsSL https://get.pulumi.com | sh

# Windows (PowerShell)
# iex ((New-Object System.Net.WebClient).DownloadString('https://get.pulumi.com/install.ps1'))

# Verify installation
pulumi version
```

### Step 2: Configure AWS Credentials

Ensure your AWS credentials are configured:

```bash
# Configure AWS CLI
aws configure

# Or set environment variables
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_REGION=us-east-1

# Verify AWS credentials
aws sts get-caller-identity
```

### Step 3: Login to Pulumi Cloud

```bash
# Login to Pulumi Cloud
pulumi login

# This will open a browser window for authentication
# Follow the prompts to complete the login
```

### Step 4: Install Project Dependencies

```bash
# Navigate to the project directory
cd infrastructure/core

# Install npm dependencies
npm install

# Verify TypeScript compilation
npm run build
```

### Step 5: Initialize Pulumi Stacks

Create the three environment stacks:

```bash
# Initialize dev stack
pulumi stack init dev
echo "✅ Dev stack created"

# Initialize staging stack
pulumi stack init staging
echo "✅ Staging stack created"

# Initialize prod stack
pulumi stack init prod
echo "✅ Prod stack created"
```

### Step 6: Configure Stack Tags

Add organizational tags for better management:

```bash
# Configure dev stack tags
pulumi stack select dev
pulumi stack tag set environment dev
pulumi stack tag set project core-infrastructure
pulumi stack tag set team platform

# Configure staging stack tags
pulumi stack select staging
pulumi stack tag set environment staging
pulumi stack tag set project core-infrastructure
pulumi stack tag set team platform

# Configure prod stack tags
pulumi stack select prod
pulumi stack tag set environment prod
pulumi stack tag set project core-infrastructure
pulumi stack tag set team platform

echo "✅ All stack tags configured"
```

### Step 7: Verify Configuration Files

Ensure all configuration files are in place:

```bash
ls -la Pulumi*.yaml

# You should see:
# - Pulumi.yaml
# - Pulumi.dev.yaml
# - Pulumi.staging.yaml
# - Pulumi.prod.yaml
```

### Step 8: Configure Secrets Encryption

Pulumi Cloud backend automatically handles encryption. To verify:

```bash
pulumi stack select dev
pulumi stack

# You should see the encryption status in the stack info
```

### Step 9: Preview Infrastructure (Dry Run)

Before deploying, preview what will be created:

```bash
# Select dev stack
pulumi stack select dev

# Preview changes
pulumi preview

# Review the output to ensure everything looks correct
```

### Step 10: Deploy to Development

Deploy to the dev environment:

```bash
pulumi up --stack dev

# Review the preview and type "yes" to confirm deployment
```

### Step 11: Verify Outputs

After successful deployment, verify the stack outputs:

```bash
# View all outputs
pulumi stack output

# View specific output
pulumi stack output vpcId
pulumi stack output publicSubnetIds
pulumi stack output privateSubnetIds
```

### Step 12: View Resources in Pulumi Cloud

1. Open your browser and go to https://app.pulumi.com
2. Navigate to your organization
3. Find the `core-infrastructure` project
4. Click on the `dev` stack
5. Explore the resources, outputs, and deployment history

## ✅ Verification Checklist

After setup, verify the following:

- [ ] All three stacks are created (dev, staging, prod)
- [ ] Dev stack deploys successfully
- [ ] VPC is created in AWS
- [ ] Public and private subnets are created
- [ ] Internet Gateway is attached
- [ ] Stack outputs are accessible
- [ ] Resources are visible in Pulumi Cloud
- [ ] Stack tags are properly set

## 🔄 Next Steps

### Deploy to Staging

```bash
pulumi stack select staging
pulumi preview
pulumi up
```

### Deploy to Production

```bash
pulumi stack select prod
pulumi preview
# Review carefully before deploying to production!
pulumi up
```

## 🚨 Troubleshooting

### Issue: "pulumi: command not found"

**Solution:** Add Pulumi to your PATH:

```bash
# Add to ~/.bashrc or ~/.zshrc
export PATH=$PATH:$HOME/.pulumi/bin
source ~/.bashrc  # or source ~/.zshrc
```

### Issue: AWS credentials not found

**Solution:** Configure AWS CLI or set environment variables:

```bash
aws configure
# or
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
```

### Issue: Stack already exists

**Solution:** Select the existing stack instead:

```bash
pulumi stack select dev
```

### Issue: TypeScript compilation errors

**Solution:** Clean and rebuild:

```bash
npm run clean
npm install
npm run build
```

### Issue: Pulumi login fails

**Solution:** Use manual token login:

```bash
# Get your access token from https://app.pulumi.com/account/tokens
pulumi login --local  # Or use file-based backend temporarily
```

## 🔐 Security Best Practices

1. **Never commit secrets** to version control
2. **Use Pulumi secrets** for sensitive values: `pulumi config set --secret`
3. **Enable MFA** on your Pulumi Cloud account
4. **Rotate AWS credentials** regularly
5. **Use IAM roles** with least privilege
6. **Enable CloudTrail** for AWS audit logging
7. **Review Pulumi Cloud audit logs** regularly

## 📊 Cost Considerations

### Development Environment
- **NAT Gateway:** Disabled (saves ~$32/month per AZ)
- **Availability Zones:** 2 (minimum for redundancy)

### Staging/Production Environments
- **NAT Gateway:** Enabled ($32/month per AZ)
- **Availability Zones:** 2-3 (high availability)

Estimated monthly costs:
- **Dev:** ~$10-15/month
- **Staging:** ~$75-100/month (2 AZs with NAT)
- **Production:** ~$110-150/month (3 AZs with NAT)

## 📚 Additional Resources

- [Pulumi Get Started](https://www.pulumi.com/docs/get-started/)
- [AWS VPC Best Practices](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-best-practices.html)
- [Pulumi AWS Examples](https://github.com/pulumi/examples)

## 🆘 Getting Help

If you encounter issues:

1. Check the [troubleshooting section](#-troubleshooting) above
2. Review Pulumi logs: `pulumi logs`
3. Check AWS CloudTrail for AWS API errors
4. Visit the Pulumi Community Slack
5. Open an issue in the project repository

---

**Setup Complete! 🎉**

Your core infrastructure is now ready for development. Remember to always test changes in the `dev` environment before promoting to staging or production.
