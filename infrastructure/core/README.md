# Core Infrastructure

This Pulumi project manages the core infrastructure resources including VPC, networking, and foundational AWS components.

## 🏗️ Architecture

The project creates a production-ready VPC architecture with:

- **VPC** with configurable CIDR block
- **Public Subnets** across multiple availability zones
- **Private Subnets** across multiple availability zones
- **Internet Gateway** for public subnet internet access
- **NAT Gateways** (optional, enabled for staging/prod) for private subnet internet access
- **Route Tables** properly configured for public and private traffic

## 📁 Project Structure

```
infrastructure/core/
├── src/
│   ├── index.ts          # Main program entry point
│   ├── config.ts         # Stack configuration management
│   └── networking.ts     # VPC and networking resources
├── package.json          # Node.js dependencies
├── tsconfig.json         # TypeScript configuration
├── Pulumi.yaml           # Pulumi project configuration
├── Pulumi.dev.yaml       # Development environment config
├── Pulumi.staging.yaml   # Staging environment config
└── Pulumi.prod.yaml      # Production environment config
```

## 🚀 Getting Started

### Prerequisites

- Node.js 18+ and npm
- Pulumi CLI installed (`curl -fsSL https://get.pulumi.com | sh`)
- AWS CLI configured with appropriate credentials
- Pulumi account (sign up at https://app.pulumi.com)

### Installation

1. **Install dependencies:**

```bash
cd infrastructure/core
npm install
```

2. **Login to Pulumi Cloud:**

```bash
pulumi login
```

3. **Select a stack:**

```bash
# For development
pulumi stack select dev

# For staging
pulumi stack select staging

# For production
pulumi stack select prod
```

### Stack Initialization (First Time Only)

If the stacks don't exist yet, initialize them:

```bash
# Create dev stack
pulumi stack init dev

# Create staging stack
pulumi stack init staging

# Create prod stack
pulumi stack init prod
```

### Configure Stack Tags

Add organizational tags to your stacks:

```bash
pulumi stack select dev
pulumi stack tag set environment dev
pulumi stack tag set project core-infrastructure
pulumi stack tag set team platform

pulumi stack select staging
pulumi stack tag set environment staging
pulumi stack tag set project core-infrastructure
pulumi stack tag set team platform

pulumi stack select prod
pulumi stack tag set environment prod
pulumi stack tag set project core-infrastructure
pulumi stack tag set team platform
```

## 🎯 Usage

### Preview Changes

Before deploying, preview the changes:

```bash
pulumi preview --stack dev
```

### Deploy Infrastructure

Deploy to a specific environment:

```bash
# Deploy to development
pulumi up --stack dev

# Deploy to staging
pulumi up --stack staging

# Deploy to production (with confirmation)
pulumi up --stack prod
```

### View Stack Outputs

After deployment, view the exported outputs:

```bash
pulumi stack output --stack dev
```

### Destroy Infrastructure

To tear down the infrastructure:

```bash
pulumi destroy --stack dev
```

## 📝 Configuration

Each environment has its own configuration file:

### Development (Pulumi.dev.yaml)
- **Region:** us-east-1
- **VPC CIDR:** 10.0.0.0/16
- **Availability Zones:** 2
- **NAT Gateway:** Disabled (cost optimization)

### Staging (Pulumi.staging.yaml)
- **Region:** us-east-1
- **VPC CIDR:** 10.2.0.0/16
- **Availability Zones:** 2
- **NAT Gateway:** Enabled

### Production (Pulumi.prod.yaml)
- **Region:** us-east-1
- **VPC CIDR:** 10.1.0.0/16
- **Availability Zones:** 3 (high availability)
- **NAT Gateway:** Enabled

## 🔐 Secrets Management

Pulumi automatically encrypts secrets using your chosen backend (Pulumi Cloud by default).

To set a secret value:

```bash
pulumi config set --secret mySecret mySecretValue
```

## 📊 Stack Outputs

The following outputs are exported and can be referenced by other stacks:

- `vpcId` - The VPC ID
- `publicSubnetIds` - Array of public subnet IDs
- `privateSubnetIds` - Array of private subnet IDs
- `environment` - The environment name
- `region` - The AWS region
- `vpcCidr` - The VPC CIDR block

### Using Stack References

Other Pulumi projects can reference these outputs:

```typescript
import * as pulumi from "@pulumi/pulumi";

const coreStack = new pulumi.StackReference("organization/core-infrastructure/dev");
const vpcId = coreStack.getOutput("vpcId");
const publicSubnetIds = coreStack.getOutput("publicSubnetIds");
```

## 🔍 Troubleshooting

### Build Errors

If you encounter TypeScript compilation errors:

```bash
npm run clean
npm run build
```

### Stack State Issues

If you need to refresh the stack state:

```bash
pulumi refresh --stack dev
```

### View Stack History

To see deployment history:

```bash
pulumi stack history --stack dev
```

## 📚 Additional Resources

- [Pulumi Documentation](https://www.pulumi.com/docs/)
- [Pulumi AWS Provider](https://www.pulumi.com/registry/packages/aws/)
- [Organizing Projects & Stacks](https://www.pulumi.com/docs/iac/guides/basics/organizing-projects-stacks/)
- [Stack Configuration](https://www.pulumi.com/docs/iac/concepts/config/)

## 🤝 Contributing

When making changes:

1. Always test in `dev` environment first
2. Run `pulumi preview` before deploying
3. Document any new configuration options
4. Update this README if adding new resources

## 📄 License

[Your License Here]
