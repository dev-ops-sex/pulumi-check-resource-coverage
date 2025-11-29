import * as pulumi from "@pulumi/pulumi";

/**
 * Configuration interface for the core infrastructure stack
 */
export interface Config {
  environment: string;
  vpcCidr: string;
  enableNatGateway: boolean;
  availabilityZones: number;
  region: string;
}

/**
 * Get and validate configuration from Pulumi stack config
 */
export function getConfig(): Config {
  const config = new pulumi.Config();
  const awsConfig = new pulumi.Config("aws");

  return {
    environment: config.require("environment"),
    vpcCidr: config.require("vpcCidr"),
    enableNatGateway: config.requireBoolean("enableNatGateway"),
    availabilityZones: config.requireNumber("availabilityZones"),
    region: awsConfig.require("region"),
  };
}
