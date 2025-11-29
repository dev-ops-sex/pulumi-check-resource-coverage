import * as pulumi from "@pulumi/pulumi";
import * as aws from "@pulumi/aws";
import { Config } from "./config";

/**
 * VPC resources interface
 */
export interface VpcResources {
  vpc: aws.ec2.Vpc;
  id: pulumi.Output<string>;
  publicSubnetIds: pulumi.Output<string>[];
  privateSubnetIds: pulumi.Output<string>[];
  internetGateway: aws.ec2.InternetGateway;
  natGateways?: aws.ec2.NatGateway[];
}

/**
 * Create VPC with public and private subnets across multiple availability zones
 */
export function createVpc(config: Config): VpcResources {
  const { environment, vpcCidr, enableNatGateway, availabilityZones } = config;

  // Create VPC
  const vpc = new aws.ec2.Vpc(`${environment}-vpc`, {
    cidrBlock: vpcCidr,
    enableDnsHostnames: true,
    enableDnsSupport: true,
    tags: {
      Name: `${environment}-vpc`,
      Environment: environment,
      ManagedBy: "Pulumi",
    },
  });

  // Get availability zones
  const azs = aws.getAvailabilityZonesOutput({
    state: "available",
  });

  // Create Internet Gateway
  const internetGateway = new aws.ec2.InternetGateway(
    `${environment}-igw`,
    {
      vpcId: vpc.id,
      tags: {
        Name: `${environment}-igw`,
        Environment: environment,
        ManagedBy: "Pulumi",
      },
    }
  );

  // Create public subnets
  const publicSubnets: aws.ec2.Subnet[] = [];
  const publicSubnetIds: pulumi.Output<string>[] = [];

  for (let i = 0; i < availabilityZones; i++) {
    const subnet = new aws.ec2.Subnet(`${environment}-public-subnet-${i + 1}`, {
      vpcId: vpc.id,
      cidrBlock: `${vpcCidr.split("/")[0].split(".").slice(0, 2).join(".")}.${i * 16}.0/20`,
      availabilityZone: azs.names[i],
      mapPublicIpOnLaunch: true,
      tags: {
        Name: `${environment}-public-subnet-${i + 1}`,
        Environment: environment,
        Type: "public",
        ManagedBy: "Pulumi",
      },
    });
    publicSubnets.push(subnet);
    publicSubnetIds.push(subnet.id);
  }

  // Create public route table
  const publicRouteTable = new aws.ec2.RouteTable(
    `${environment}-public-rt`,
    {
      vpcId: vpc.id,
      tags: {
        Name: `${environment}-public-rt`,
        Environment: environment,
        ManagedBy: "Pulumi",
      },
    }
  );

  // Create route to Internet Gateway
  new aws.ec2.Route(`${environment}-public-route`, {
    routeTableId: publicRouteTable.id,
    destinationCidrBlock: "0.0.0.0/0",
    gatewayId: internetGateway.id,
  });

  // Associate public subnets with public route table
  publicSubnets.forEach((subnet, i) => {
    new aws.ec2.RouteTableAssociation(
      `${environment}-public-rta-${i + 1}`,
      {
        subnetId: subnet.id,
        routeTableId: publicRouteTable.id,
      }
    );
  });

  // Create private subnets
  const privateSubnets: aws.ec2.Subnet[] = [];
  const privateSubnetIds: pulumi.Output<string>[] = [];

  for (let i = 0; i < availabilityZones; i++) {
    const subnet = new aws.ec2.Subnet(
      `${environment}-private-subnet-${i + 1}`,
      {
        vpcId: vpc.id,
        cidrBlock: `${vpcCidr.split("/")[0].split(".").slice(0, 2).join(".")}.${(i * 16) + 128}.0/20`,
        availabilityZone: azs.names[i],
        tags: {
          Name: `${environment}-private-subnet-${i + 1}`,
          Environment: environment,
          Type: "private",
          ManagedBy: "Pulumi",
        },
      }
    );
    privateSubnets.push(subnet);
    privateSubnetIds.push(subnet.id);
  }

  // Optionally create NAT Gateways for private subnet internet access
  let natGateways: aws.ec2.NatGateway[] | undefined;

  if (enableNatGateway) {
    natGateways = [];

    for (let i = 0; i < availabilityZones; i++) {
      // Allocate Elastic IP for NAT Gateway
      const eip = new aws.ec2.Eip(`${environment}-nat-eip-${i + 1}`, {
        domain: "vpc",
        tags: {
          Name: `${environment}-nat-eip-${i + 1}`,
          Environment: environment,
          ManagedBy: "Pulumi",
        },
      });

      // Create NAT Gateway
      const natGateway = new aws.ec2.NatGateway(
        `${environment}-nat-${i + 1}`,
        {
          subnetId: publicSubnets[i].id,
          allocationId: eip.id,
          tags: {
            Name: `${environment}-nat-${i + 1}`,
            Environment: environment,
            ManagedBy: "Pulumi",
          },
        }
      );
      natGateways.push(natGateway);

      // Create private route table for this AZ
      const privateRouteTable = new aws.ec2.RouteTable(
        `${environment}-private-rt-${i + 1}`,
        {
          vpcId: vpc.id,
          tags: {
            Name: `${environment}-private-rt-${i + 1}`,
            Environment: environment,
            ManagedBy: "Pulumi",
          },
        }
      );

      // Create route to NAT Gateway
      new aws.ec2.Route(`${environment}-private-route-${i + 1}`, {
        routeTableId: privateRouteTable.id,
        destinationCidrBlock: "0.0.0.0/0",
        natGatewayId: natGateway.id,
      });

      // Associate private subnet with private route table
      new aws.ec2.RouteTableAssociation(
        `${environment}-private-rta-${i + 1}`,
        {
          subnetId: privateSubnets[i].id,
          routeTableId: privateRouteTable.id,
        }
      );
    }
  } else {
    // Create a single private route table without NAT Gateway
    const privateRouteTable = new aws.ec2.RouteTable(
      `${environment}-private-rt`,
      {
        vpcId: vpc.id,
        tags: {
          Name: `${environment}-private-rt`,
          Environment: environment,
          ManagedBy: "Pulumi",
        },
      }
    );

    // Associate all private subnets with the private route table
    privateSubnets.forEach((subnet, i) => {
      new aws.ec2.RouteTableAssociation(
        `${environment}-private-rta-${i + 1}`,
        {
          subnetId: subnet.id,
          routeTableId: privateRouteTable.id,
        }
      );
    });
  }

  return {
    vpc,
    id: vpc.id,
    publicSubnetIds,
    privateSubnetIds,
    internetGateway,
    natGateways,
  };
}
