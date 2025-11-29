# @pulumi-components/s3-bucket

A reusable Pulumi component for creating AWS S3 buckets with security best practices built-in.

## Features

- **Versioning**: Automatically enabled by default to track object changes
- **Server-side Encryption**: AES256 or KMS encryption for data at rest
- **Public Access Block**: Blocks all public access by default
- **Automatic Tagging**: Adds management tags to track resources
- **Type-Safe**: Full TypeScript support with comprehensive types

## Installation

This package is designed to be used within a monorepo. Add it to your project's dependencies:

```json
{
  "dependencies": {
    "@pulumi-components/s3-bucket": "1.0.0"
  }
}
```

## Usage

### Basic Usage

```typescript
import { S3Bucket } from "@pulumi-components/s3-bucket";

const bucket = new S3Bucket("my-app-assets", {
  bucketName: "my-app-assets-dev",
  tags: {
    Environment: "dev",
    Project: "my-app",
  },
});

export const bucketArn = bucket.arn;
export const bucketName = bucket.bucketName;
```

### With KMS Encryption

```typescript
import { S3Bucket } from "@pulumi-components/s3-bucket";
import * as aws from "@pulumi/aws";

// Create a KMS key
const kmsKey = new aws.kms.Key("bucket-key", {
  description: "KMS key for S3 bucket encryption",
});

const bucket = new S3Bucket("secure-bucket", {
  bucketName: "my-secure-bucket",
  encryptionType: "aws:kms",
  kmsKeyId: kmsKey.id,
  tags: {
    Security: "high",
  },
});
```

### Disable Versioning

```typescript
import { S3Bucket } from "@pulumi-components/s3-bucket";

const bucket = new S3Bucket("temp-bucket", {
  bucketName: "my-temp-bucket",
  enableVersioning: false,
  tags: {
    Temporary: "true",
  },
});
```

### Allow Public Access (Use with Caution)

```typescript
import { S3Bucket } from "@pulumi-components/s3-bucket";

const bucket = new S3Bucket("public-website", {
  bucketName: "my-public-website",
  blockPublicAccess: false,
  tags: {
    Type: "public-website",
  },
});
```

## API Reference

### S3Bucket

The main component class that creates an S3 bucket with best practices.

#### Constructor

```typescript
constructor(
  name: string,
  args: S3BucketArgs,
  opts?: pulumi.ComponentResourceOptions
)
```

**Parameters:**

- `name` (string): The logical name of the component
- `args` (S3BucketArgs): Configuration options for the S3 bucket
- `opts` (pulumi.ComponentResourceOptions, optional): Standard Pulumi resource options

#### Properties

- `bucket` (aws.s3.BucketV2): The underlying S3 bucket resource
- `bucketName` (pulumi.Output<string>): The name of the created bucket
- `arn` (pulumi.Output<string>): The ARN of the created bucket

### S3BucketArgs

Configuration interface for the S3Bucket component.

#### Properties

- `bucketName` (pulumi.Input<string>, optional): The name of the S3 bucket
- `enableVersioning` (boolean, optional): Enable versioning (default: true)
- `blockPublicAccess` (boolean, optional): Block public access (default: true)
- `encryptionType` ("AES256" | "aws:kms", optional): Encryption type (default: "AES256")
- `kmsKeyId` (pulumi.Input<string>, optional): KMS key ID for encryption (required if encryptionType is "aws:kms")
- `tags` (Record<string, string>, optional): Resource tags

## Best Practices

This component implements AWS S3 security best practices:

1. **Encryption at Rest**: All buckets are encrypted by default using AES256
2. **Versioning**: Enabled by default to prevent accidental deletions
3. **Public Access**: Blocked by default to prevent data leaks
4. **Tagging**: Automatic tagging for resource management and cost allocation

## Testing

Run the test suite:

```bash
npm test
```

Run type checking:

```bash
npm run type-check
```

## Building

Build the component:

```bash
npm run build
```

This will compile TypeScript to JavaScript in the `dist/` directory.

## Contributing

When contributing to this component:

1. Maintain backward compatibility
2. Add tests for new features
3. Update documentation
4. Follow TypeScript best practices
5. Ensure all tests pass

## License

MIT
