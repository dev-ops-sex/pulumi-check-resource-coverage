/**
 * Infrastructure Core
 * Depends on @pulumi-coverage/s3-bucket
 */

import { S3BucketComponent, S3BucketConfig, createS3Bucket } from '@pulumi-coverage/s3-bucket';

export interface InfrastructureConfig {
  projectName: string;
  environment: string;
}

export class InfrastructureCore {
  private config: InfrastructureConfig;
  private buckets: Map<string, S3BucketComponent>;

  constructor(config: InfrastructureConfig) {
    this.config = config;
    this.buckets = new Map();
  }

  public addBucket(name: string, bucketConfig: S3BucketConfig): void {
    const bucket = createS3Bucket(bucketConfig);
    this.buckets.set(name, bucket);
  }

  public getBucket(name: string): S3BucketComponent | undefined {
    return this.buckets.get(name);
  }

  public listBuckets(): string[] {
    return Array.from(this.buckets.keys());
  }

  public getProjectName(): string {
    return this.config.projectName;
  }

  public getEnvironment(): string {
    return this.config.environment;
  }
}

export function createInfrastructure(config: InfrastructureConfig): InfrastructureCore {
  return new InfrastructureCore(config);
}
