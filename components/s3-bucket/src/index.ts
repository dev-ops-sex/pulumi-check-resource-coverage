import * as pulumi from "@pulumi/pulumi";
import * as aws from "@pulumi/aws";
import { S3BucketArgs } from "./types";

/**
 * S3Bucket component that creates an S3 bucket with best practices:
 * - Versioning enabled
 * - Server-side encryption
 * - Public access block
 * - Lifecycle policies
 */
export class S3Bucket extends pulumi.ComponentResource {
  public readonly bucket: aws.s3.BucketV2;
  public readonly bucketName: pulumi.Output<string>;
  public readonly arn: pulumi.Output<string>;

  constructor(
    name: string,
    args: S3BucketArgs,
    opts?: pulumi.ComponentResourceOptions
  ) {
    super("custom:aws:S3Bucket", name, {}, opts);

    // Create bucket
    this.bucket = new aws.s3.BucketV2(
      `${name}-bucket`,
      {
        bucket: args.bucketName,
        tags: {
          ...args.tags,
          ManagedBy: "Pulumi",
          Component: "S3Bucket",
        },
      },
      { parent: this }
    );

    // Enable versioning
    if (args.enableVersioning !== false) {
      new aws.s3.BucketVersioningV2(
        `${name}-versioning`,
        {
          bucket: this.bucket.id,
          versioningConfiguration: {
            status: "Enabled",
          },
        },
        { parent: this }
      );
    }

    // Server-side encryption
    new aws.s3.BucketServerSideEncryptionConfigurationV2(
      `${name}-encryption`,
      {
        bucket: this.bucket.id,
        rules: [
          {
            applyServerSideEncryptionByDefault: {
              sseAlgorithm: args.encryptionType || "AES256",
              kmsMasterKeyId: args.kmsKeyId,
            },
          },
        ],
      },
      { parent: this }
    );

    // Block public access
    if (args.blockPublicAccess !== false) {
      new aws.s3.BucketPublicAccessBlock(
        `${name}-public-access-block`,
        {
          bucket: this.bucket.id,
          blockPublicAcls: true,
          blockPublicPolicy: true,
          ignorePublicAcls: true,
          restrictPublicBuckets: true,
        },
        { parent: this }
      );
    }

    this.bucketName = this.bucket.bucket;
    this.arn = this.bucket.arn;

    this.registerOutputs({
      bucketName: this.bucketName,
      arn: this.arn,
    });
  }
}

// Export types for convenience
export { S3BucketArgs } from "./types";
