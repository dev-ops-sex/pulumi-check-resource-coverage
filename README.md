# Pulumi Components Monorepo

A monorepo containing reusable Pulumi component resources for building cloud infrastructure with best practices built-in.

## 📂 Repository Structure

```
.
├── components/          # Reusable Pulumi components
│   ├── s3-bucket/      # S3 bucket component with security best practices
│   └── README.md       # Components library documentation
├── package.json        # Root workspace configuration
└── README.md          # This file
```

## 🚀 Available Components

### @pulumi-components/s3-bucket

A production-ready S3 bucket component that implements AWS security best practices:

- ✅ Automatic versioning
- ✅ Server-side encryption (AES256 or KMS)
- ✅ Public access blocking by default
- ✅ Comprehensive tagging
- ✅ Full TypeScript support

[View Documentation](./components/s3-bucket/README.md)

## 🛠️ Getting Started

### Installation

This is a monorepo using npm workspaces. To install all dependencies:

```bash
npm install
```

### Building Components

Build all components:

```bash
npm run build
```

Build a specific component:

```bash
cd components/s3-bucket
npm run build
```

### Running Tests

Test all components:

```bash
npm test
```

Test a specific component:

```bash
cd components/s3-bucket
npm test
```

### Type Checking

```bash
npm run type-check
```

## 📚 Usage Example

```typescript
import { S3Bucket } from "@pulumi-components/s3-bucket";

const bucket = new S3Bucket("my-app-assets", {
  bucketName: "my-app-assets-dev",
  enableVersioning: true,
  blockPublicAccess: true,
  encryptionType: "AES256",
  tags: {
    Environment: "dev",
    Project: "my-app",
  },
});

export const bucketArn = bucket.arn;
export const bucketName = bucket.bucketName;
```

## 📖 Documentation

- [Components Library Overview](./components/README.md)
- [S3 Bucket Component](./components/s3-bucket/README.md)

## 🔮 Future Components

Planned components for this library:

- **vpc-network**: VPC with public/private subnets
- **eks-cluster**: EKS cluster with node groups
- **rds-database**: RDS database with backups
- **lambda-function**: Lambda function with monitoring

## 🤝 Contributing

Contributions are welcome! To add a new component:

1. Create a new directory under `components/`
2. Follow the standard component structure
3. Implement comprehensive tests
4. Document usage examples
5. Update relevant README files

## 📄 License

MIT