/**
 * Application Entry Point
 * Depends on @pulumi-coverage/s3-bucket and @pulumi-coverage/infrastructure-core
 */

import { createS3Bucket } from '@pulumi-coverage/s3-bucket';
import { createInfrastructure } from '@pulumi-coverage/infrastructure-core';

function main(): void {
  console.log('Pulumi Resource Coverage Checker');
  console.log('=================================\n');

  // Create infrastructure
  const infra = createInfrastructure({
    projectName: 'pulumi-coverage',
    environment: 'production'
  });

  console.log(`Project: ${infra.getProjectName()}`);
  console.log(`Environment: ${infra.getEnvironment()}\n`);

  // Add S3 buckets
  infra.addBucket('data-bucket', {
    bucketName: 'pulumi-coverage-data',
    region: 'us-east-1',
    versioning: true
  });

  infra.addBucket('logs-bucket', {
    bucketName: 'pulumi-coverage-logs',
    region: 'us-east-1',
    versioning: false
  });

  // List buckets
  console.log('Configured buckets:');
  infra.listBuckets().forEach(name => {
    const bucket = infra.getBucket(name);
    if (bucket) {
      console.log(`  - ${name}: ${bucket.getBucketName()} (${bucket.getRegion()})`);
      console.log(`    ARN: ${bucket.getArn()}`);
      console.log(`    Versioning: ${bucket.isVersioningEnabled() ? 'enabled' : 'disabled'}`);
    }
  });

  // Direct S3 bucket usage
  console.log('\nDirect S3 bucket creation:');
  const directBucket = createS3Bucket({
    bucketName: 'pulumi-coverage-temp',
    region: 'us-west-2'
  });
  console.log(`  - ${directBucket.getBucketName()} in ${directBucket.getRegion()}`);
}

main();
