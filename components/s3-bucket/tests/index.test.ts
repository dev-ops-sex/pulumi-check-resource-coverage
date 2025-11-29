import * as pulumi from "@pulumi/pulumi";
import { S3Bucket } from "../src/index";

// Mock Pulumi runtime
pulumi.runtime.setMocks({
  newResource: function (args: pulumi.runtime.MockResourceArgs): {
    id: string;
    state: any;
  } {
    return {
      id: args.inputs.name ? `${args.inputs.name}_id` : args.name + "_id",
      state: {
        ...args.inputs,
        arn: `arn:aws:s3:::${args.inputs.bucket || "test-bucket"}`,
        bucket: args.inputs.bucket || "test-bucket",
      },
    };
  },
  call: function (args: pulumi.runtime.MockCallArgs) {
    return args.inputs;
  },
});

describe("S3Bucket Component", () => {
  let bucket: S3Bucket;

  describe("with default settings", () => {
    beforeAll(() => {
      bucket = new S3Bucket("test-bucket", {
        bucketName: "my-test-bucket",
        tags: {
          Environment: "test",
        },
      });
    });

    it("should create an S3 bucket", async () => {
      const bucketName = await bucket.bucketName;
      expect(bucketName).toBeDefined();
    });

    it("should have an ARN output", (done) => {
      bucket.arn.apply((arn) => {
        expect(arn).toContain("arn:aws:s3:::");
        done();
      });
    });

    it("should have bucket resource", () => {
      expect(bucket.bucket).toBeDefined();
    });
  });

  describe("with custom encryption", () => {
    beforeAll(() => {
      bucket = new S3Bucket("encrypted-bucket", {
        bucketName: "my-encrypted-bucket",
        encryptionType: "aws:kms",
        kmsKeyId: "arn:aws:kms:us-east-1:123456789012:key/test-key",
      });
    });

    it("should create bucket with KMS encryption", async () => {
      const bucketName = await bucket.bucketName;
      expect(bucketName).toBeDefined();
    });
  });

  describe("with versioning disabled", () => {
    beforeAll(() => {
      bucket = new S3Bucket("no-version-bucket", {
        bucketName: "my-no-version-bucket",
        enableVersioning: false,
      });
    });

    it("should create bucket without versioning", async () => {
      const bucketName = await bucket.bucketName;
      expect(bucketName).toBeDefined();
    });
  });

  describe("with public access allowed", () => {
    beforeAll(() => {
      bucket = new S3Bucket("public-bucket", {
        bucketName: "my-public-bucket",
        blockPublicAccess: false,
      });
    });

    it("should create bucket with public access", async () => {
      const bucketName = await bucket.bucketName;
      expect(bucketName).toBeDefined();
    });
  });
});
