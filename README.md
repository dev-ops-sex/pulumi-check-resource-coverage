# Infrastructure Projects

This repository contains Infrastructure as Code (IaC) projects for managing cloud infrastructure using Pulumi.

## 📁 Projects

### Core Infrastructure (`infrastructure/core/`)

Foundational infrastructure including VPC, networking, and core AWS resources.

**Status:** ✅ Development Complete

**Documentation:**
- [README](./infrastructure/core/README.md) - Full project documentation
- [QUICKSTART](./infrastructure/core/QUICKSTART.md) - Get started in 5 minutes
- [SETUP](./infrastructure/core/SETUP.md) - Detailed setup guide
- [ARCHITECTURE](./infrastructure/core/ARCHITECTURE.md) - Design and architecture
- [TROUBLESHOOTING](./infrastructure/core/TROUBLESHOOTING.md) - Problem solving guide

**Quick Start:**
```bash
cd infrastructure/core
npm install
pulumi login
pulumi stack init dev
pulumi up --stack dev
```

## 🏗️ Architecture

```
infrastructure/
└── core/              # Core networking and VPC
    ├── src/
    │   ├── index.ts       # Main entry point
    │   ├── config.ts      # Configuration management
    │   └── networking.ts  # VPC and networking resources
    ├── Pulumi.yaml
    ├── Pulumi.dev.yaml
    ├── Pulumi.staging.yaml
    └── Pulumi.prod.yaml
```

## 🚀 Getting Started

### Prerequisites

- Node.js 18+
- Pulumi CLI
- AWS CLI configured
- Pulumi Cloud account

### Installation

1. **Install Pulumi:**
   ```bash
   curl -fsSL https://get.pulumi.com | sh
   ```

2. **Login to Pulumi Cloud:**
   ```bash
   pulumi login
   ```

3. **Configure AWS:**
   ```bash
   aws configure
   ```

4. **Deploy Infrastructure:**
   ```bash
   cd infrastructure/core
   npm install
   pulumi stack init dev
   pulumi up --stack dev
   ```

## 📚 Documentation

- **Core Infrastructure:** See [infrastructure/core/README.md](./infrastructure/core/README.md)
- **Project Checklist:** See [infrastructure/core/PROJECT_CHECKLIST.md](./infrastructure/core/PROJECT_CHECKLIST.md)

## 🔗 Related Resources

- [Pulumi Documentation](https://www.pulumi.com/docs/)
- [AWS Documentation](https://docs.aws.amazon.com/)
- [Pulumi AWS Provider](https://www.pulumi.com/registry/packages/aws/)

## 📝 Contributing

When contributing to infrastructure code:

1. Always test in `dev` environment first
2. Run `pulumi preview` before deploying
3. Document all configuration changes
4. Update relevant documentation
5. Follow the established patterns

## 🔐 Security

- Never commit secrets or credentials
- Use Pulumi secrets for sensitive values
- Follow principle of least privilege
- Enable MFA on cloud accounts
- Review security groups and NACLs

## 💰 Cost Management

Infrastructure costs by environment:
- **Dev:** ~$0-10/month
- **Staging:** ~$60-80/month
- **Production:** ~$90-120/month

See [infrastructure/core/ARCHITECTURE.md](./infrastructure/core/ARCHITECTURE.md#-cost-analysis) for detailed cost breakdown.

## 🆘 Support

- **Documentation:** Check project README files
- **Troubleshooting:** See [TROUBLESHOOTING.md](./infrastructure/core/TROUBLESHOOTING.md)
- **Issues:** Create a GitHub issue
- **Chat:** #platform-team on Slack

## 📊 Project Status

| Project | Status | Last Updated |
|---------|--------|--------------|
| Core Infrastructure | ✅ Development Complete | 2025-11-29 |

## 📄 License

[Your License Here]

---

**Maintained by:** Platform Team
**Last Updated:** 2025-11-29
