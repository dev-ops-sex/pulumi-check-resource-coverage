import * as pulumi from "@pulumi/pulumi";
import * as aws from "@pulumi/aws";
import { getConfig } from "./config";
import { createVpc } from "./networking";

// Get stack configuration
const config = getConfig();

// Create VPC and networking resources
const vpc = createVpc(config);

// Export outputs for stack references
export const vpcId = vpc.id;
export const publicSubnetIds = pulumi.output(vpc.publicSubnetIds);
export const privateSubnetIds = pulumi.output(vpc.privateSubnetIds);
export const environment = config.environment;
export const region = config.region;
export const vpcCidr = config.vpcCidr;

// Export additional metadata
export const stackInfo = {
  projectName: pulumi.getProject(),
  stackName: pulumi.getStack(),
  organization: pulumi.getOrganization(),
};
