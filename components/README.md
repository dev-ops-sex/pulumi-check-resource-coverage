# Pulumi Component Resources Library

A collection of reusable Pulumi component resources for building cloud infrastructure with best practices built-in.

## Overview

This library provides pre-built, production-ready Pulumi components that encapsulate AWS infrastructure patterns. Each component implements security best practices, proper resource configuration, and comprehensive TypeScript types.

## Available Components

### @pulumi-components/s3-bucket

A reusable S3 bucket component with security best practices:

- Automatic versioning
- Server-side encryption (AES256 or KMS)
- Public access blocking
- Comprehensive tagging

[Documentation](./s3-bucket/README.md)

## Usage in Projects

These components are designed to be used across infrastructure projects in a monorepo. To use a component:

```typescript
import { S3Bucket } from "@pulumi-components/s3-bucket";

const bucket = new S3Bucket("my-bucket", {
  bucketName: "my-app-data",
  tags: {
    Environment: "production",
  },
});
```

## Component Structure

Each component follows a consistent structure:

```
component-name/
├── src/
│   ├── index.ts       # Main component implementation
│   └── types.ts       # TypeScript types and interfaces
├── tests/
│   └── index.test.ts  # Unit tests
├── package.json       # Package configuration
├── tsconfig.json      # TypeScript configuration
├── jest.config.js     # Jest test configuration
└── README.md          # Component documentation
```

## Development

### Building Components

To build a specific component:

```bash
cd components/<component-name>
npm install
npm run build
```

### Testing Components

Run tests for a component:

```bash
cd components/<component-name>
npm test
```

### Type Checking

Verify TypeScript types:

```bash
cd components/<component-name>
npm run type-check
```

## Component Best Practices

When creating new components:

1. **Use ComponentResource**: Extend `pulumi.ComponentResource` for all components
2. **Implement Best Practices**: Include security, monitoring, and operational best practices
3. **Comprehensive Types**: Provide full TypeScript types and JSDoc comments
4. **Default to Secure**: Make secure configurations the default
5. **Export Outputs**: Register and export important resource outputs
6. **Parent Resources**: Always set `parent: this` for child resources
7. **Documentation**: Include inline documentation and usage examples
8. **Testing**: Write unit tests using Pulumi mocks

## Future Components

Planned components for this library:

- **vpc-network**: VPC with public/private subnets
- **eks-cluster**: EKS cluster with node groups
- **rds-database**: RDS database with backups
- **lambda-function**: Lambda function with monitoring

## Contributing

To contribute a new component:

1. Create a new directory under `components/`
2. Follow the standard component structure
3. Implement comprehensive tests
4. Document usage examples
5. Update this README with the new component

## Resources

- [Pulumi Component Resources](https://www.pulumi.com/docs/iac/concepts/resources/components/)
- [Pulumi Best Practices](https://www.pulumi.com/docs/using-pulumi/best-practices/)
- [AWS Best Practices](https://aws.amazon.com/architecture/well-architected/)

## License

MIT
