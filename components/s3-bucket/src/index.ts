/**
 * S3 Bucket Component
 * This is a sample component that can be used by other packages
 */

export interface S3BucketConfig {
  bucketName: string;
  region: string;
  versioning?: boolean;
}

export class S3BucketComponent {
  private config: S3BucketConfig;

  constructor(config: S3BucketConfig) {
    this.config = config;
  }

  public getBucketName(): string {
    return this.config.bucketName;
  }

  public getRegion(): string {
    return this.config.region;
  }

  public isVersioningEnabled(): boolean {
    return this.config.versioning ?? false;
  }

  public getArn(): string {
    return `arn:aws:s3:::${this.config.bucketName}`;
  }

  public getFullConfig(): S3BucketConfig {
    return { ...this.config };
  }
}

export function createS3Bucket(config: S3BucketConfig): S3BucketComponent {
  return new S3BucketComponent(config);
}
// Test comment
