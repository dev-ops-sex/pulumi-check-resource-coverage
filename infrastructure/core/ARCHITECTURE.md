# Core Infrastructure Architecture

## 🏗️ Overview

This document describes the architecture and design decisions for the core infrastructure managed by this Pulumi project.

## 📐 Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                           AWS Region (us-east-1)                │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                VPC (10.x.0.0/16)                          │ │
│  │                                                           │ │
│  │  ┌─────────────────────────────────────────────────────┐ │ │
│  │  │  Availability Zone 1                                │ │ │
│  │  │                                                     │ │ │
│  │  │  ┌────────────────────┐  ┌────────────────────┐   │ │ │
│  │  │  │  Public Subnet     │  │  Private Subnet    │   │ │ │
│  │  │  │  (10.x.0.0/20)     │  │  (10.x.128.0/20)   │   │ │ │
│  │  │  │                    │  │                    │   │ │ │
│  │  │  │  - Internet GW     │  │  - NAT Gateway*    │   │ │ │
│  │  │  │  - Public Route    │  │  - Private Route   │   │ │ │
│  │  │  └────────────────────┘  └────────────────────┘   │ │ │
│  │  └─────────────────────────────────────────────────────┘ │ │
│  │                                                           │ │
│  │  ┌─────────────────────────────────────────────────────┐ │ │
│  │  │  Availability Zone 2                                │ │ │
│  │  │                                                     │ │ │
│  │  │  ┌────────────────────┐  ┌────────────────────┐   │ │ │
│  │  │  │  Public Subnet     │  │  Private Subnet    │   │ │ │
│  │  │  │  (10.x.16.0/20)    │  │  (10.x.144.0/20)   │   │ │ │
│  │  │  │                    │  │                    │   │ │ │
│  │  │  │  - Internet GW     │  │  - NAT Gateway*    │   │ │ │
│  │  │  │  - Public Route    │  │  - Private Route   │   │ │ │
│  │  │  └────────────────────┘  └────────────────────┘   │ │ │
│  │  └─────────────────────────────────────────────────────┘ │ │
│  │                                                           │ │
│  │  ┌─────────────────────────────────────────────────────┐ │ │
│  │  │  Availability Zone 3 (Production Only)              │ │ │
│  │  │                                                     │ │ │
│  │  │  ┌────────────────────┐  ┌────────────────────┐   │ │ │
│  │  │  │  Public Subnet     │  │  Private Subnet    │   │ │ │
│  │  │  │  (10.x.32.0/20)    │  │  (10.x.160.0/20)   │   │ │ │
│  │  │  │                    │  │                    │   │ │ │
│  │  │  │  - Internet GW     │  │  - NAT Gateway*    │   │ │ │
│  │  │  │  - Public Route    │  │  - Private Route   │   │ │ │
│  │  │  └────────────────────┘  └────────────────────┘   │ │ │
│  │  └─────────────────────────────────────────────────────┘ │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘

* NAT Gateway enabled in staging/prod, disabled in dev
```

## 🎯 Design Principles

### 1. **Multi-Environment Support**
- Separate stacks for dev, staging, and production
- Environment-specific configurations
- Isolated infrastructure per environment

### 2. **High Availability**
- Resources distributed across multiple availability zones
- Redundant networking components
- Fault-tolerant design

### 3. **Security by Design**
- Private subnets for backend resources
- Public subnets only for internet-facing components
- Network isolation and segmentation
- Security groups and NACLs (to be added)

### 4. **Cost Optimization**
- NAT Gateways disabled in dev (saves ~$32/month per AZ)
- Reduced AZ count in non-production environments
- Right-sized resources per environment

### 5. **Scalability**
- Modular design for easy extension
- Support for additional availability zones
- Flexible CIDR allocation

## 🌐 Networking Architecture

### VPC Design

#### CIDR Allocation Strategy
- **Dev:** 10.0.0.0/16 (65,536 IPs)
- **Staging:** 10.2.0.0/16 (65,536 IPs)
- **Production:** 10.1.0.0/16 (65,536 IPs)

#### Subnet Allocation

Each environment uses a consistent subnet allocation pattern:

**Public Subnets (per AZ):**
- AZ1: x.x.0.0/20 (4,096 IPs)
- AZ2: x.x.16.0/20 (4,096 IPs)
- AZ3: x.x.32.0/20 (4,096 IPs)

**Private Subnets (per AZ):**
- AZ1: x.x.128.0/20 (4,096 IPs)
- AZ2: x.x.144.0/20 (4,096 IPs)
- AZ3: x.x.160.0/20 (4,096 IPs)

### Routing

#### Public Subnets
- **Route:** 0.0.0.0/0 → Internet Gateway
- **Purpose:** Internet-facing resources (ALB, NAT Gateway)
- **Auto-assign Public IP:** Enabled

#### Private Subnets
- **Route (with NAT):** 0.0.0.0/0 → NAT Gateway
- **Route (without NAT):** Local VPC only
- **Purpose:** Backend services, databases, internal applications
- **Auto-assign Public IP:** Disabled

## 📊 Component Details

### VPC (Virtual Private Cloud)
- **DNS Support:** Enabled
- **DNS Hostnames:** Enabled
- **DHCP Options:** Default
- **Tenancy:** Default

### Internet Gateway
- One per VPC
- Shared across all public subnets
- Provides internet connectivity for public resources

### NAT Gateway
- **Production:** One per availability zone (high availability)
- **Staging:** One per availability zone
- **Dev:** Disabled (cost optimization)
- Enables private subnet instances to access the internet

### Subnets
- **/20 CIDR blocks** provide 4,096 IPs per subnet
- Reserved AWS IPs: 5 per subnet
- Usable IPs: ~4,091 per subnet

## 🔒 Security Considerations

### Current Implementation
- ✅ Network isolation (VPC)
- ✅ Public/private subnet separation
- ✅ Internet Gateway for public access
- ✅ NAT Gateway for private subnet egress

### Future Enhancements
- 🔲 Security Groups for resource-level firewall
- 🔲 Network ACLs for subnet-level firewall
- 🔲 VPC Flow Logs for network monitoring
- 🔲 AWS PrivateLink for service access
- 🔲 Transit Gateway for multi-VPC connectivity
- 🔲 VPN or Direct Connect for on-premises connectivity

## 💰 Cost Analysis

### Development Environment
| Resource | Count | Monthly Cost (Approx) |
|----------|-------|----------------------|
| VPC | 1 | $0 |
| Subnets | 4 (2 public + 2 private) | $0 |
| Internet Gateway | 1 | $0 |
| NAT Gateway | 0 | $0 |
| Elastic IPs | 0 | $0 |
| **Total** | | **~$0/month** |

*Note: Data transfer costs apply separately*

### Staging Environment
| Resource | Count | Monthly Cost (Approx) |
|----------|-------|----------------------|
| VPC | 1 | $0 |
| Subnets | 4 (2 public + 2 private) | $0 |
| Internet Gateway | 1 | $0 |
| NAT Gateway | 2 | $64 ($32 × 2) |
| Elastic IPs | 2 | $0 (in use) |
| **Total** | | **~$64/month** |

*Note: Data transfer costs apply separately*

### Production Environment
| Resource | Count | Monthly Cost (Approx) |
|----------|-------|----------------------|
| VPC | 1 | $0 |
| Subnets | 6 (3 public + 3 private) | $0 |
| Internet Gateway | 1 | $0 |
| NAT Gateway | 3 | $96 ($32 × 3) |
| Elastic IPs | 3 | $0 (in use) |
| **Total** | | **~$96/month** |

*Note: Data transfer costs apply separately*

## 🔄 Disaster Recovery

### RTO (Recovery Time Objective)
- Infrastructure can be redeployed in ~10-15 minutes
- DNS propagation may add additional time

### RPO (Recovery Point Objective)
- Infrastructure as Code means zero data loss
- State stored in Pulumi Cloud backend
- Automatic backups of Pulumi state

### Disaster Recovery Strategy
1. **Infrastructure:** Pulumi code in version control
2. **State:** Pulumi Cloud backend (encrypted, backed up)
3. **Secrets:** Encrypted in Pulumi backend
4. **Multi-AZ:** Resources distributed across AZs
5. **Multi-Region:** Can deploy to additional regions

## 📈 Scalability Considerations

### Current Capacity
- **Dev:** Supports hundreds of small instances
- **Staging:** Supports thousands of instances
- **Prod:** Supports thousands of instances across 3 AZs

### Growth Path
1. Add more subnets as needed
2. Increase VPC CIDR if IP exhaustion occurs (requires new VPC)
3. Scale to additional regions
4. Implement Transit Gateway for complex topologies

## 🔗 Integration Points

### Current Stack Outputs
These outputs can be referenced by other Pulumi stacks:

```typescript
import * as pulumi from "@pulumi/pulumi";

const coreStack = new pulumi.StackReference(
  "organization/core-infrastructure/prod"
);

const vpcId = coreStack.getOutput("vpcId");
const publicSubnetIds = coreStack.getOutput("publicSubnetIds");
const privateSubnetIds = coreStack.getOutput("privateSubnetIds");
```

### Future Stacks
- **Application Stack:** Will reference VPC and subnets
- **Database Stack:** Will use private subnets
- **Monitoring Stack:** Will access VPC for CloudWatch integration

## 🚦 Traffic Flow

### Inbound Internet Traffic
1. Internet → Internet Gateway
2. Internet Gateway → Public Subnet
3. Public Subnet → Load Balancer / Public Instance

### Outbound Traffic (Private Subnet)
1. Private Instance → Private Subnet Route Table
2. Private Subnet Route Table → NAT Gateway (if enabled)
3. NAT Gateway → Internet Gateway
4. Internet Gateway → Internet

### Internal Traffic
1. Resource → VPC CIDR
2. Stays within VPC
3. No internet gateway traversal

## 📝 Best Practices Implemented

✅ **Multi-AZ deployment** for high availability
✅ **Separate public and private subnets**
✅ **Cost optimization** (no NAT in dev)
✅ **DNS support enabled** for friendly names
✅ **Consistent naming** and tagging
✅ **Infrastructure as Code** with Pulumi
✅ **Environment separation** (dev/staging/prod)
✅ **Modular code structure**

## 🔮 Future Roadmap

### Phase 2: Enhanced Security
- [ ] Implement Security Groups
- [ ] Configure Network ACLs
- [ ] Enable VPC Flow Logs
- [ ] Set up AWS GuardDuty

### Phase 3: Advanced Networking
- [ ] VPN Gateway for remote access
- [ ] Transit Gateway for multi-VPC
- [ ] PrivateLink for AWS services
- [ ] Custom DNS with Route53

### Phase 4: Monitoring & Observability
- [ ] CloudWatch dashboards
- [ ] VPC Flow Logs analysis
- [ ] Network performance monitoring
- [ ] Cost allocation tags

## 📚 References

- [AWS VPC Documentation](https://docs.aws.amazon.com/vpc/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [Pulumi AWS Provider](https://www.pulumi.com/registry/packages/aws/)
- [VPC CIDR Best Practices](https://aws.amazon.com/answers/networking/vpc-cidr-best-practices/)

---

**Document Version:** 1.0
**Last Updated:** 2025-11-29
**Maintained By:** Platform Team
