/**
 * Example usage of the S3Bucket component
 * This file demonstrates how to use the component in a Pulumi program
 */

import { S3Bucket } from "@pulumi-components/s3-bucket";

// Example 1: Basic S3 bucket with defaults
const basicBucket = new S3Bucket("app-assets", {
  bucketName: "my-app-assets-prod",
  tags: {
    Environment: "production",
    Project: "my-app",
    ManagedBy: "Pulumi",
  },
});

// Export the bucket information
export const basicBucketName = basicBucket.bucketName;
export const basicBucketArn = basicBucket.arn;

// Example 2: S3 bucket with KMS encryption
const secureBucket = new S3Bucket("secure-data", {
  bucketName: "my-secure-data-prod",
  encryptionType: "aws:kms",
  // Note: In a real scenario, you would create a KMS key first
  // kmsKeyId: kmsKey.id,
  tags: {
    Environment: "production",
    Security: "high",
    Compliance: "required",
  },
});

export const secureBucketName = secureBucket.bucketName;
export const secureBucketArn = secureBucket.arn;

// Example 3: Temporary bucket without versioning
const tempBucket = new S3Bucket("temp-storage", {
  bucketName: "my-temp-storage",
  enableVersioning: false,
  tags: {
    Environment: "development",
    Temporary: "true",
  },
});

export const tempBucketName = tempBucket.bucketName;

// Example 4: Public website bucket (use with caution)
const websiteBucket = new S3Bucket("public-website", {
  bucketName: "my-public-website",
  blockPublicAccess: false,
  tags: {
    Environment: "production",
    Type: "public-website",
  },
});

export const websiteBucketName = websiteBucket.bucketName;
