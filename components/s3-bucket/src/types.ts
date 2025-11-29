import * as pulumi from "@pulumi/pulumi";

export interface S3BucketArgs {
  /**
   * The name of the S3 bucket
   */
  bucketName?: pulumi.Input<string>;

  /**
   * Enable versioning (default: true)
   */
  enableVersioning?: boolean;

  /**
   * Block public access (default: true)
   */
  blockPublicAccess?: boolean;

  /**
   * Encryption type: AES256 or aws:kms (default: AES256)
   */
  encryptionType?: "AES256" | "aws:kms";

  /**
   * KMS key ID for encryption (required if encryptionType is aws:kms)
   */
  kmsKeyId?: pulumi.Input<string>;

  /**
   * Resource tags
   */
  tags?: Record<string, string>;
}
