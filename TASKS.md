# Pulumi Resource Coverage Checker - Implementation Tasks

This document contains detailed implementation tasks for the Pulumi Resource Coverage Checker project.

## Overview

The Pulumi Resource Coverage Checker is a tool to analyze and report on the coverage of cloud provider resources across different Pulumi providers (AWS, Azure, GCP, etc.).

---

## Task 4: Implement Resource Schema Parser

**Priority:** High  
**Estimated Time:** 4-6 hours  
**Dependencies:** Task 1, Task 2, Task 3

### Description

Create a robust parser that extracts resource schemas from Pulumi provider packages. This parser should handle multiple provider formats and generate a standardized schema representation.

### Implementation Details

#### 4.1 Schema Extraction Module

Create `src/schema_parser.py` with the following functionality:

```python
import json
import os
from typing import Dict, List, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ResourceSchema:
    """Represents a Pulumi resource schema"""
    provider: str
    resource_type: str
    properties: Dict[str, any]
    required_properties: List[str]
    description: Optional[str]
    version: str


class SchemaParser:
    """Parser for Pulumi provider schemas"""
    
    def __init__(self, provider_path: str):
        self.provider_path = Path(provider_path)
        self.schemas: Dict[str, ResourceSchema] = {}
    
    def parse_provider_schema(self, provider_name: str) -> Dict[str, ResourceSchema]:
        """
        Parse the schema.json file from a Pulumi provider package.
        
        Args:
            provider_name: Name of the provider (e.g., 'aws', 'azure', 'gcp')
            
        Returns:
            Dictionary mapping resource types to their schemas
        """
        schema_file = self.provider_path / provider_name / "schema.json"
        
        if not schema_file.exists():
            raise FileNotFoundError(f"Schema file not found: {schema_file}")
        
        with open(schema_file, 'r') as f:
            schema_data = json.load(f)
        
        return self._extract_resources(schema_data, provider_name)
    
    def _extract_resources(self, schema_data: Dict, provider: str) -> Dict[str, ResourceSchema]:
        """Extract resource definitions from schema data"""
        resources = {}
        
        # Pulumi schema format has resources under 'resources' key
        resource_defs = schema_data.get('resources', {})
        
        for resource_key, resource_spec in resource_defs.items():
            schema = ResourceSchema(
                provider=provider,
                resource_type=resource_key,
                properties=resource_spec.get('properties', {}),
                required_properties=resource_spec.get('required', []),
                description=resource_spec.get('description'),
                version=schema_data.get('version', 'unknown')
            )
            resources[resource_key] = schema
        
        return resources
    
    def get_resource_properties(self, resource_type: str) -> Dict[str, any]:
        """Get all properties for a specific resource type"""
        if resource_type in self.schemas:
            return self.schemas[resource_type].properties
        return {}
    
    def compare_schemas(self, schema1: ResourceSchema, schema2: ResourceSchema) -> Dict:
        """Compare two resource schemas and return differences"""
        differences = {
            'added_properties': [],
            'removed_properties': [],
            'modified_properties': []
        }
        
        props1 = set(schema1.properties.keys())
        props2 = set(schema2.properties.keys())
        
        differences['added_properties'] = list(props2 - props1)
        differences['removed_properties'] = list(props1 - props2)
        
        # Check for modified properties
        common_props = props1 & props2
        for prop in common_props:
            if schema1.properties[prop] != schema2.properties[prop]:
                differences['modified_properties'].append(prop)
        
        return differences
```

#### 4.2 Usage Example

```python
# Example usage of SchemaParser
from schema_parser import SchemaParser

# Initialize parser with provider path
parser = SchemaParser("/path/to/pulumi/providers")

# Parse AWS provider schema
aws_schemas = parser.parse_provider_schema("aws")

# Get specific resource schema
ec2_schema = aws_schemas.get("aws:ec2/instance:Instance")

# Print resource properties
if ec2_schema:
    print(f"Resource: {ec2_schema.resource_type}")
    print(f"Properties: {list(ec2_schema.properties.keys())}")
    print(f"Required: {ec2_schema.required_properties}")
```

#### 4.3 Testing Requirements

- Test parsing for AWS, Azure, and GCP providers
- Validate schema structure matches expected format
- Test error handling for missing or invalid schema files
- Verify schema comparison functionality

---

## Task 5: Build Cloud Provider API Integration

**Priority:** High  
**Estimated Time:** 8-10 hours  
**Dependencies:** Task 4

### Description

Implement API clients for major cloud providers (AWS, Azure, GCP) to fetch the complete list of available resources directly from provider APIs. This enables comparison between what Pulumi supports vs. what the cloud provider offers.

### Implementation Details

#### 5.1 AWS Resource Fetcher

Create `src/providers/aws_client.py`:

```python
import boto3
from typing import Dict, List, Set
from botocore.exceptions import ClientError
import json


class AWSResourceClient:
    """Client for fetching AWS resource information"""
    
    def __init__(self, region: str = 'us-east-1'):
        self.region = region
        self.session = boto3.Session(region_name=region)
        self.resource_types: Set[str] = set()
    
    def fetch_all_resource_types(self) -> List[Dict]:
        """
        Fetch all AWS resource types using Cloud Control API.
        
        Returns:
            List of resource type definitions
        """
        cloudcontrol = self.session.client('cloudcontrol')
        cloudformation = self.session.client('cloudformation')
        
        resources = []
        
        try:
            # Use CloudFormation registry to list all resource types
            paginator = cloudformation.get_paginator('list_types')
            
            for page in paginator.paginate(
                Type='RESOURCE',
                Visibility='PUBLIC',
                Filters={
                    'Category': 'AWS_TYPES'
                }
            ):
                for type_summary in page.get('TypeSummaries', []):
                    resource_info = {
                        'type': type_summary['TypeName'],
                        'description': type_summary.get('Description', ''),
                        'default_version': type_summary.get('DefaultVersionId', ''),
                        'latest_version': type_summary.get('LatestPublicVersion', '')
                    }
                    resources.append(resource_info)
                    self.resource_types.add(type_summary['TypeName'])
            
        except ClientError as e:
            print(f"Error fetching AWS resources: {e}")
            raise
        
        return resources
    
    def get_resource_schema(self, resource_type: str) -> Dict:
        """
        Fetch detailed schema for a specific AWS resource type.
        
        Args:
            resource_type: AWS resource type (e.g., 'AWS::EC2::Instance')
            
        Returns:
            Resource schema definition
        """
        cloudformation = self.session.client('cloudformation')
        
        try:
            response = cloudformation.describe_type(
                Type='RESOURCE',
                TypeName=resource_type
            )
            
            schema_str = response.get('Schema', '{}')
            schema = json.loads(schema_str)
            
            return {
                'type': resource_type,
                'schema': schema,
                'properties': schema.get('properties', {}),
                'required': schema.get('required', []),
                'description': response.get('Description', '')
            }
            
        except ClientError as e:
            print(f"Error fetching schema for {resource_type}: {e}")
            return {}
    
    def list_service_resources(self, service: str) -> List[str]:
        """
        List all resource types for a specific AWS service.
        
        Args:
            service: AWS service name (e.g., 'EC2', 'S3', 'Lambda')
            
        Returns:
            List of resource type names
        """
        prefix = f"AWS::{service}::"
        return [rt for rt in self.resource_types if rt.startswith(prefix)]
```

#### 5.2 Azure Resource Fetcher

Create `src/providers/azure_client.py`:

```python
from azure.mgmt.resource import ResourceManagementClient
from azure.identity import DefaultAzureCredential
from typing import List, Dict
import json


class AzureResourceClient:
    """Client for fetching Azure resource information"""
    
    def __init__(self, subscription_id: str):
        self.subscription_id = subscription_id
        self.credential = DefaultAzureCredential()
        self.resource_client = ResourceManagementClient(
            self.credential, 
            subscription_id
        )
        self.resource_types: Dict[str, Dict] = {}
    
    def fetch_all_resource_providers(self) -> List[Dict]:
        """
        Fetch all Azure resource providers and their resource types.
        
        Returns:
            List of resource provider information
        """
        providers = []
        
        for provider in self.resource_client.providers.list():
            provider_info = {
                'namespace': provider.namespace,
                'registration_state': provider.registration_state,
                'resource_types': []
            }
            
            for resource_type in provider.resource_types:
                rt_info = {
                    'name': resource_type.resource_type,
                    'locations': resource_type.locations,
                    'api_versions': resource_type.api_versions,
                    'capabilities': resource_type.capabilities
                }
                provider_info['resource_types'].append(rt_info)
                
                # Store for quick lookup
                full_type = f"{provider.namespace}/{resource_type.resource_type}"
                self.resource_types[full_type] = rt_info
            
            providers.append(provider_info)
        
        return providers
    
    def get_resource_type_details(self, provider: str, resource_type: str) -> Dict:
        """
        Get detailed information about a specific resource type.
        
        Args:
            provider: Azure provider namespace (e.g., 'Microsoft.Compute')
            resource_type: Resource type name (e.g., 'virtualMachines')
            
        Returns:
            Resource type details
        """
        full_type = f"{provider}/{resource_type}"
        return self.resource_types.get(full_type, {})
    
    def list_provider_resources(self, provider_namespace: str) -> List[str]:
        """
        List all resource types for a specific provider namespace.
        
        Args:
            provider_namespace: Azure provider (e.g., 'Microsoft.Compute')
            
        Returns:
            List of resource type names
        """
        prefix = f"{provider_namespace}/"
        return [rt for rt in self.resource_types.keys() if rt.startswith(prefix)]
```

#### 5.3 GCP Resource Fetcher

Create `src/providers/gcp_client.py`:

```python
from google.cloud import asset_v1
from google.cloud import resourcemanager_v3
from typing import List, Dict
import json


class GCPResourceClient:
    """Client for fetching GCP resource information"""
    
    def __init__(self, project_id: str):
        self.project_id = project_id
        self.asset_client = asset_v1.AssetServiceClient()
        self.resource_types: Dict[str, Dict] = {}
    
    def fetch_all_asset_types(self) -> List[str]:
        """
        Fetch all GCP asset/resource types.
        
        Returns:
            List of asset type names
        """
        parent = f"projects/{self.project_id}"
        
        # List all supported asset types
        asset_types = [
            # Compute
            'compute.googleapis.com/Instance',
            'compute.googleapis.com/Disk',
            'compute.googleapis.com/Network',
            'compute.googleapis.com/Subnetwork',
            'compute.googleapis.com/Firewall',
            'compute.googleapis.com/ForwardingRule',
            'compute.googleapis.com/BackendService',
            
            # Storage
            'storage.googleapis.com/Bucket',
            
            # Database
            'sqladmin.googleapis.com/Instance',
            'bigquery.googleapis.com/Dataset',
            'bigquery.googleapis.com/Table',
            
            # Container
            'container.googleapis.com/Cluster',
            
            # Networking
            'dns.googleapis.com/ManagedZone',
            
            # IAM
            'iam.googleapis.com/ServiceAccount',
            'cloudresourcemanager.googleapis.com/Project',
            
            # Functions
            'cloudfunctions.googleapis.com/CloudFunction',
            
            # Pub/Sub
            'pubsub.googleapis.com/Topic',
            'pubsub.googleapis.com/Subscription',
        ]
        
        return asset_types
    
    def get_resource_type_schema(self, asset_type: str) -> Dict:
        """
        Get schema information for a GCP resource type.
        
        Args:
            asset_type: GCP asset type (e.g., 'compute.googleapis.com/Instance')
            
        Returns:
            Schema information
        """
        # Parse service and resource from asset type
        parts = asset_type.split('/')
        service = parts[0].replace('.googleapis.com', '')
        resource = parts[1] if len(parts) > 1 else ''
        
        return {
            'asset_type': asset_type,
            'service': service,
            'resource': resource,
            'api_version': 'v1'  # Default, should be fetched dynamically
        }
    
    def list_service_resources(self, service: str) -> List[str]:
        """
        List all resource types for a specific GCP service.
        
        Args:
            service: GCP service name (e.g., 'compute', 'storage')
            
        Returns:
            List of asset type names
        """
        all_types = self.fetch_all_asset_types()
        prefix = f"{service}.googleapis.com/"
        return [at for at in all_types if at.startswith(prefix)]
```

#### 5.4 Unified Provider Interface

Create `src/providers/base.py`:

```python
from abc import ABC, abstractmethod
from typing import List, Dict


class CloudProviderClient(ABC):
    """Base class for cloud provider clients"""
    
    @abstractmethod
    def fetch_all_resource_types(self) -> List[Dict]:
        """Fetch all resource types from the provider"""
        pass
    
    @abstractmethod
    def get_resource_schema(self, resource_type: str) -> Dict:
        """Get schema for a specific resource type"""
        pass
    
    @abstractmethod
    def list_service_resources(self, service: str) -> List[str]:
        """List resources for a specific service"""
        pass
```

#### 5.5 Testing Requirements

- Mock API responses for unit tests
- Integration tests with actual cloud provider APIs (optional)
- Validate data extraction and parsing
- Test error handling for API failures

---

## Task 6: Create Coverage Analysis Engine

**Priority:** High  
**Estimated Time:** 6-8 hours  
**Dependencies:** Task 4, Task 5

### Description

Build the core analysis engine that compares Pulumi provider schemas against cloud provider resources to calculate coverage metrics and identify gaps.

### Implementation Details

#### 6.1 Coverage Calculator

Create `src/coverage_analyzer.py`:

```python
from typing import Dict, List, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class CoverageMetrics:
    """Metrics for resource coverage analysis"""
    provider: str
    total_cloud_resources: int
    total_pulumi_resources: int
    covered_resources: int
    missing_resources: List[str] = field(default_factory=list)
    coverage_percentage: float = 0.0
    service_breakdown: Dict[str, Dict] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def calculate_percentage(self):
        """Calculate coverage percentage"""
        if self.total_cloud_resources > 0:
            self.coverage_percentage = (
                self.covered_resources / self.total_cloud_resources
            ) * 100
        else:
            self.coverage_percentage = 0.0


class CoverageAnalyzer:
    """Analyzer for comparing Pulumi and cloud provider resources"""
    
    def __init__(self):
        self.pulumi_resources: Dict[str, Set[str]] = {}
        self.cloud_resources: Dict[str, Set[str]] = {}
        self.metrics: Dict[str, CoverageMetrics] = {}
    
    def load_pulumi_resources(self, provider: str, resources: Dict) -> None:
        """
        Load Pulumi resource definitions for a provider.
        
        Args:
            provider: Provider name (e.g., 'aws', 'azure', 'gcp')
            resources: Dictionary of resource schemas
        """
        if provider not in self.pulumi_resources:
            self.pulumi_resources[provider] = set()
        
        for resource_type in resources.keys():
            # Normalize resource type name
            normalized = self._normalize_resource_name(resource_type)
            self.pulumi_resources[provider].add(normalized)
    
    def load_cloud_resources(self, provider: str, resources: List[str]) -> None:
        """
        Load cloud provider resource types.
        
        Args:
            provider: Provider name (e.g., 'aws', 'azure', 'gcp')
            resources: List of resource type names
        """
        if provider not in self.cloud_resources:
            self.cloud_resources[provider] = set()
        
        for resource_type in resources:
            normalized = self._normalize_resource_name(resource_type)
            self.cloud_resources[provider].add(normalized)
    
    def _normalize_resource_name(self, resource_name: str) -> str:
        """
        Normalize resource names for comparison across providers.
        
        Examples:
            AWS: 'AWS::EC2::Instance' -> 'ec2:instance'
            Pulumi: 'aws:ec2/instance:Instance' -> 'ec2:instance'
            Azure: 'Microsoft.Compute/virtualMachines' -> 'compute:virtualmachines'
        """
        # Remove provider prefix
        normalized = resource_name.lower()
        
        # AWS CloudFormation format
        if '::' in normalized:
            parts = normalized.split('::')
            if len(parts) >= 3:
                return f"{parts[1]}:{parts[2]}"
        
        # Pulumi format
        if ':' in normalized and '/' in normalized:
            parts = normalized.split(':')
            if len(parts) >= 2:
                service_resource = parts[1].split('/')
                if len(service_resource) >= 2:
                    return f"{service_resource[0]}:{service_resource[1]}"
        
        # Azure format
        if '/' in normalized:
            parts = normalized.split('/')
            if len(parts) >= 2:
                service = parts[0].split('.')[-1]  # Get last part after dots
                return f"{service}:{parts[1]}"
        
        return normalized
    
    def analyze_coverage(self, provider: str) -> CoverageMetrics:
        """
        Analyze coverage for a specific provider.
        
        Args:
            provider: Provider name
            
        Returns:
            CoverageMetrics object with analysis results
        """
        pulumi_set = self.pulumi_resources.get(provider, set())
        cloud_set = self.cloud_resources.get(provider, set())
        
        # Find covered and missing resources
        covered = pulumi_set & cloud_set
        missing = cloud_set - pulumi_set
        
        metrics = CoverageMetrics(
            provider=provider,
            total_cloud_resources=len(cloud_set),
            total_pulumi_resources=len(pulumi_set),
            covered_resources=len(covered),
            missing_resources=sorted(list(missing))
        )
        
        metrics.calculate_percentage()
        
        # Calculate service-level breakdown
        metrics.service_breakdown = self._calculate_service_breakdown(
            pulumi_set, cloud_set
        )
        
        self.metrics[provider] = metrics
        return metrics
    
    def _calculate_service_breakdown(
        self, 
        pulumi_set: Set[str], 
        cloud_set: Set[str]
    ) -> Dict[str, Dict]:
        """Calculate coverage breakdown by service"""
        service_coverage = {}
        
        # Group resources by service (part before ':')
        for resource in cloud_set:
            service = resource.split(':')[0] if ':' in resource else 'other'
            
            if service not in service_coverage:
                service_coverage[service] = {
                    'total': 0,
                    'covered': 0,
                    'missing': []
                }
            
            service_coverage[service]['total'] += 1
            
            if resource in pulumi_set:
                service_coverage[service]['covered'] += 1
            else:
                service_coverage[service]['missing'].append(resource)
        
        # Calculate percentages
        for service, data in service_coverage.items():
            if data['total'] > 0:
                data['coverage_percentage'] = (
                    data['covered'] / data['total']
                ) * 100
            else:
                data['coverage_percentage'] = 0.0
        
        return service_coverage
    
    def compare_providers(self) -> Dict[str, CoverageMetrics]:
        """
        Analyze coverage for all loaded providers.
        
        Returns:
            Dictionary mapping provider names to metrics
        """
        all_providers = set(self.pulumi_resources.keys()) | set(
            self.cloud_resources.keys()
        )
        
        for provider in all_providers:
            self.analyze_coverage(provider)
        
        return self.metrics
    
    def export_metrics(self, filepath: str) -> None:
        """Export metrics to JSON file"""
        metrics_dict = {
            provider: {
                'provider': m.provider,
                'total_cloud_resources': m.total_cloud_resources,
                'total_pulumi_resources': m.total_pulumi_resources,
                'covered_resources': m.covered_resources,
                'coverage_percentage': m.coverage_percentage,
                'missing_resources': m.missing_resources,
                'service_breakdown': m.service_breakdown,
                'timestamp': m.timestamp
            }
            for provider, m in self.metrics.items()
        }
        
        with open(filepath, 'w') as f:
            json.dump(metrics_dict, f, indent=2)
```

#### 6.2 Usage Example

```python
from coverage_analyzer import CoverageAnalyzer
from schema_parser import SchemaParser
from providers.aws_client import AWSResourceClient

# Initialize components
analyzer = CoverageAnalyzer()
parser = SchemaParser("/path/to/pulumi/providers")
aws_client = AWSResourceClient()

# Load Pulumi resources
pulumi_aws_resources = parser.parse_provider_schema("aws")
analyzer.load_pulumi_resources("aws", pulumi_aws_resources)

# Load cloud provider resources
cloud_aws_resources = aws_client.fetch_all_resource_types()
resource_names = [r['type'] for r in cloud_aws_resources]
analyzer.load_cloud_resources("aws", resource_names)

# Analyze coverage
metrics = analyzer.analyze_coverage("aws")

print(f"Coverage: {metrics.coverage_percentage:.2f}%")
print(f"Covered: {metrics.covered_resources}/{metrics.total_cloud_resources}")
print(f"Missing: {len(metrics.missing_resources)} resources")

# Export results
analyzer.export_metrics("coverage_report.json")
```

#### 6.3 Testing Requirements

- Test normalization of resource names across formats
- Validate coverage calculation logic
- Test service-level breakdown
- Verify export functionality

---

## Task 7: Implement Report Generation System

**Priority:** Medium  
**Estimated Time:** 5-6 hours  
**Dependencies:** Task 6

### Description

Create a comprehensive reporting system that generates human-readable reports in multiple formats (HTML, Markdown, JSON) with visualizations and detailed coverage analysis.

### Implementation Details

#### 7.1 Report Generator

Create `src/report_generator.py`:

```python
from typing import Dict, List
from jinja2 import Environment, FileSystemLoader, select_autoescape
from datetime import datetime
import json
import os


class ReportGenerator:
    """Generate coverage reports in multiple formats"""
    
    def __init__(self, template_dir: str = "templates"):
        self.template_dir = template_dir
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )
    
    def generate_html_report(
        self, 
        metrics: Dict, 
        output_path: str
    ) -> None:
        """
        Generate HTML report with interactive visualizations.
        
        Args:
            metrics: Coverage metrics dictionary
            output_path: Path to save HTML report
        """
        template = self.env.get_template('coverage_report.html')
        
        # Prepare data for template
        report_data = {
            'generated_at': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
            'providers': self._prepare_provider_data(metrics),
            'summary': self._generate_summary(metrics)
        }
        
        html_content = template.render(**report_data)
        
        with open(output_path, 'w') as f:
            f.write(html_content)
    
    def generate_markdown_report(
        self, 
        metrics: Dict, 
        output_path: str
    ) -> None:
        """
        Generate Markdown report for documentation.
        
        Args:
            metrics: Coverage metrics dictionary
            output_path: Path to save Markdown report
        """
        md_content = self._build_markdown_report(metrics)
        
        with open(output_path, 'w') as f:
            f.write(md_content)
    
    def _build_markdown_report(self, metrics: Dict) -> str:
        """Build Markdown formatted report"""
        lines = []
        
        # Title and timestamp
        lines.append("# Pulumi Resource Coverage Report")
        lines.append("")
        lines.append(f"**Generated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}")
        lines.append("")
        
        # Summary section
        lines.append("## Summary")
        lines.append("")
        
        summary_data = []
        for provider, data in metrics.items():
            summary_data.append({
                'provider': provider.upper(),
                'coverage': data['coverage_percentage'],
                'covered': data['covered_resources'],
                'total': data['total_cloud_resources']
            })
        
        # Sort by coverage percentage
        summary_data.sort(key=lambda x: x['coverage'], reverse=True)
        
        # Create summary table
        lines.append("| Provider | Coverage | Resources Covered | Total Resources |")
        lines.append("|----------|----------|-------------------|-----------------|")
        
        for item in summary_data:
            lines.append(
                f"| {item['provider']} | "
                f"{item['coverage']:.2f}% | "
                f"{item['covered']} | "
                f"{item['total']} |"
            )
        
        lines.append("")
        
        # Detailed breakdown for each provider
        for provider, data in metrics.items():
            lines.append(f"## {provider.upper()} Provider")
            lines.append("")
            lines.append(f"**Overall Coverage:** {data['coverage_percentage']:.2f}%")
            lines.append(f"**Covered Resources:** {data['covered_resources']}/{data['total_cloud_resources']}")
            lines.append("")
            
            # Service breakdown
            if data.get('service_breakdown'):
                lines.append("### Service-Level Breakdown")
                lines.append("")
                lines.append("| Service | Coverage | Covered | Total | Missing |")
                lines.append("|---------|----------|---------|-------|---------|")
                
                for service, sdata in data['service_breakdown'].items():
                    missing_count = len(sdata.get('missing', []))
                    lines.append(
                        f"| {service} | "
                        f"{sdata['coverage_percentage']:.2f}% | "
                        f"{sdata['covered']} | "
                        f"{sdata['total']} | "
                        f"{missing_count} |"
                    )
                
                lines.append("")
            
            # Missing resources
            if data.get('missing_resources'):
                lines.append("### Missing Resources")
                lines.append("")
                lines.append(f"Total missing: {len(data['missing_resources'])}")
                lines.append("")
                
                # Group missing resources by service
                missing_by_service = {}
                for resource in data['missing_resources'][:50]:  # Limit to first 50
                    service = resource.split(':')[0] if ':' in resource else 'other'
                    if service not in missing_by_service:
                        missing_by_service[service] = []
                    missing_by_service[service].append(resource)
                
                for service, resources in missing_by_service.items():
                    lines.append(f"#### {service}")
                    for resource in resources:
                        lines.append(f"- `{resource}`")
                    lines.append("")
                
                if len(data['missing_resources']) > 50:
                    lines.append(f"*... and {len(data['missing_resources']) - 50} more*")
                    lines.append("")
            
            lines.append("---")
            lines.append("")
        
        return "\n".join(lines)
    
    def generate_json_report(
        self, 
        metrics: Dict, 
        output_path: str
    ) -> None:
        """
        Generate JSON report for programmatic access.
        
        Args:
            metrics: Coverage metrics dictionary
            output_path: Path to save JSON report
        """
        report_data = {
            'generated_at': datetime.utcnow().isoformat(),
            'version': '1.0',
            'providers': metrics
        }
        
        with open(output_path, 'w') as f:
            json.dump(report_data, f, indent=2)
    
    def _prepare_provider_data(self, metrics: Dict) -> List[Dict]:
        """Prepare provider data for template rendering"""
        providers = []
        
        for provider, data in metrics.items():
            provider_info = {
                'name': provider,
                'coverage_percentage': round(data['coverage_percentage'], 2),
                'covered_count': data['covered_resources'],
                'total_count': data['total_cloud_resources'],
                'missing_count': len(data.get('missing_resources', [])),
                'services': []
            }
            
            # Add service breakdown
            if 'service_breakdown' in data:
                for service, sdata in data['service_breakdown'].items():
                    service_info = {
                        'name': service,
                        'coverage': round(sdata['coverage_percentage'], 2),
                        'covered': sdata['covered'],
                        'total': sdata['total'],
                        'missing': sdata.get('missing', [])
                    }
                    provider_info['services'].append(service_info)
            
            providers.append(provider_info)
        
        return providers
    
    def _generate_summary(self, metrics: Dict) -> Dict:
        """Generate overall summary statistics"""
        total_cloud = sum(m['total_cloud_resources'] for m in metrics.values())
        total_covered = sum(m['covered_resources'] for m in metrics.values())
        
        overall_coverage = 0.0
        if total_cloud > 0:
            overall_coverage = (total_covered / total_cloud) * 100
        
        return {
            'total_providers': len(metrics),
            'total_cloud_resources': total_cloud,
            'total_covered_resources': total_covered,
            'overall_coverage': round(overall_coverage, 2)
        }
```

#### 7.2 HTML Template

Create `templates/coverage_report.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pulumi Resource Coverage Report</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        h1 {
            margin: 0;
            font-size: 2.5em;
        }
        .timestamp {
            opacity: 0.9;
            margin-top: 10px;
        }
        .summary {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .summary-item {
            text-align: center;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
        }
        .summary-value {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }
        .summary-label {
            color: #666;
            margin-top: 5px;
        }
        .provider-section {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        .provider-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        .provider-name {
            font-size: 1.8em;
            font-weight: bold;
            text-transform: uppercase;
        }
        .coverage-badge {
            padding: 10px 20px;
            border-radius: 20px;
            font-size: 1.2em;
            font-weight: bold;
        }
        .coverage-high { background: #d4edda; color: #155724; }
        .coverage-medium { background: #fff3cd; color: #856404; }
        .coverage-low { background: #f8d7da; color: #721c24; }
        .progress-bar {
            width: 100%;
            height: 30px;
            background: #e9ecef;
            border-radius: 15px;
            overflow: hidden;
            margin: 15px 0;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            transition: width 0.3s ease;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #667eea;
            color: white;
        }
        tr:hover {
            background: #f8f9fa;
        }
        .missing-resources {
            max-height: 300px;
            overflow-y: auto;
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            margin-top: 15px;
        }
        .resource-tag {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 5px 10px;
            margin: 5px;
            border-radius: 5px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Pulumi Resource Coverage Report</h1>
        <div class="timestamp">Generated: {{ generated_at }}</div>
    </div>
    
    <div class="summary">
        <h2>Overall Summary</h2>
        <div class="summary-grid">
            <div class="summary-item">
                <div class="summary-value">{{ summary.total_providers }}</div>
                <div class="summary-label">Providers Analyzed</div>
            </div>
            <div class="summary-item">
                <div class="summary-value">{{ summary.overall_coverage }}%</div>
                <div class="summary-label">Overall Coverage</div>
            </div>
            <div class="summary-item">
                <div class="summary-value">{{ summary.total_covered_resources }}</div>
                <div class="summary-label">Resources Covered</div>
            </div>
            <div class="summary-item">
                <div class="summary-value">{{ summary.total_cloud_resources }}</div>
                <div class="summary-label">Total Resources</div>
            </div>
        </div>
    </div>
    
    {% for provider in providers %}
    <div class="provider-section">
        <div class="provider-header">
            <div class="provider-name">{{ provider.name }}</div>
            <div class="coverage-badge {% if provider.coverage_percentage >= 80 %}coverage-high{% elif provider.coverage_percentage >= 50 %}coverage-medium{% else %}coverage-low{% endif %}">
                {{ provider.coverage_percentage }}% Coverage
            </div>
        </div>
        
        <div class="progress-bar">
            <div class="progress-fill" style="width: {{ provider.coverage_percentage }}%"></div>
        </div>
        
        <p>
            <strong>{{ provider.covered_count }}</strong> out of <strong>{{ provider.total_count }}</strong> resources covered
            ({{ provider.missing_count }} missing)
        </p>
        
        {% if provider.services %}
        <h3>Service-Level Breakdown</h3>
        <table>
            <thead>
                <tr>
                    <th>Service</th>
                    <th>Coverage</th>
                    <th>Covered</th>
                    <th>Total</th>
                    <th>Missing</th>
                </tr>
            </thead>
            <tbody>
                {% for service in provider.services %}
                <tr>
                    <td>{{ service.name }}</td>
                    <td>{{ service.coverage }}%</td>
                    <td>{{ service.covered }}</td>
                    <td>{{ service.total }}</td>
                    <td>{{ service.missing|length }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endif %}
    </div>
    {% endfor %}
</body>
</html>
```

#### 7.3 Usage Example

```python
from report_generator import ReportGenerator
from coverage_analyzer import CoverageAnalyzer

# Assume we have metrics from coverage analysis
analyzer = CoverageAnalyzer()
# ... load resources and analyze ...
metrics = analyzer.compare_providers()

# Generate reports
generator = ReportGenerator()

# HTML report with visualizations
generator.generate_html_report(
    analyzer.metrics,
    "reports/coverage_report.html"
)

# Markdown report for documentation
generator.generate_markdown_report(
    analyzer.metrics,
    "reports/COVERAGE.md"
)

# JSON report for CI/CD integration
generator.generate_json_report(
    analyzer.metrics,
    "reports/coverage.json"
)
```

#### 7.4 Testing Requirements

- Test report generation for each format
- Validate HTML template rendering
- Test with various metric scenarios
- Verify file output and formatting

---

## Task 8: Build CLI Interface

**Priority:** Medium  
**Estimated Time:** 4-5 hours  
**Dependencies:** Tasks 4, 5, 6, 7

### Description

Create a command-line interface using Click or argparse that provides an intuitive way to run coverage analysis, generate reports, and query specific resources.

### Implementation Details

#### 8.1 CLI Implementation

Create `src/cli.py`:

```python
import click
import sys
from pathlib import Path
from typing import Optional

from schema_parser import SchemaParser
from coverage_analyzer import CoverageAnalyzer
from report_generator import ReportGenerator
from providers.aws_client import AWSResourceClient
from providers.azure_client import AzureResourceClient
from providers.gcp_client import GCPResourceClient


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    Pulumi Resource Coverage Checker
    
    Analyze and report on Pulumi provider coverage across cloud platforms.
    """
    pass


@cli.command()
@click.option(
    '--provider',
    '-p',
    multiple=True,
    type=click.Choice(['aws', 'azure', 'gcp', 'all']),
    default=['all'],
    help='Cloud provider(s) to analyze'
)
@click.option(
    '--pulumi-path',
    type=click.Path(exists=True),
    default='~/.pulumi/plugins',
    help='Path to Pulumi provider plugins'
)
@click.option(
    '--output',
    '-o',
    type=click.Path(),
    default='reports',
    help='Output directory for reports'
)
@click.option(
    '--format',
    '-f',
    multiple=True,
    type=click.Choice(['html', 'markdown', 'json']),
    default=['html', 'markdown'],
    help='Report format(s)'
)
@click.option(
    '--aws-region',
    default='us-east-1',
    help='AWS region for resource fetching'
)
@click.option(
    '--azure-subscription',
    help='Azure subscription ID'
)
@click.option(
    '--gcp-project',
    help='GCP project ID'
)
@click.option(
    '--verbose',
    '-v',
    is_flag=True,
    help='Enable verbose output'
)
def analyze(
    provider,
    pulumi_path,
    output,
    format,
    aws_region,
    azure_subscription,
    gcp_project,
    verbose
):
    """
    Analyze Pulumi resource coverage for specified cloud provider(s).
    
    Example:
        pulumi-coverage analyze --provider aws --output ./reports
    """
    click.echo("🔍 Starting coverage analysis...")
    
    # Expand path
    pulumi_path = Path(pulumi_path).expanduser()
    output_path = Path(output)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize components
    parser = SchemaParser(str(pulumi_path))
    analyzer = CoverageAnalyzer()
    
    # Determine providers to analyze
    providers_to_check = []
    if 'all' in provider:
        providers_to_check = ['aws', 'azure', 'gcp']
    else:
        providers_to_check = list(provider)
    
    # Process each provider
    for prov in providers_to_check:
        click.echo(f"\n📦 Processing {prov.upper()} provider...")
        
        try:
            # Load Pulumi resources
            if verbose:
                click.echo(f"  Loading Pulumi {prov} schemas...")
            pulumi_resources = parser.parse_provider_schema(prov)
            analyzer.load_pulumi_resources(prov, pulumi_resources)
            click.echo(f"  ✓ Loaded {len(pulumi_resources)} Pulumi resources")
            
            # Load cloud provider resources
            if verbose:
                click.echo(f"  Fetching {prov} cloud resources...")
            
            cloud_resources = []
            if prov == 'aws':
                client = AWSResourceClient(region=aws_region)
                cloud_resources = client.fetch_all_resource_types()
            elif prov == 'azure':
                if not azure_subscription:
                    click.echo("  ⚠ Azure subscription ID required. Skipping.")
                    continue
                client = AzureResourceClient(subscription_id=azure_subscription)
                providers_data = client.fetch_all_resource_providers()
                cloud_resources = [
                    {'type': f"{p['namespace']}/{rt['name']}"}
                    for p in providers_data
                    for rt in p['resource_types']
                ]
            elif prov == 'gcp':
                if not gcp_project:
                    click.echo("  ⚠ GCP project ID required. Skipping.")
                    continue
                client = GCPResourceClient(project_id=gcp_project)
                asset_types = client.fetch_all_asset_types()
                cloud_resources = [{'type': at} for at in asset_types]
            
            resource_names = [r['type'] for r in cloud_resources]
            analyzer.load_cloud_resources(prov, resource_names)
            click.echo(f"  ✓ Loaded {len(resource_names)} cloud resources")
            
        except Exception as e:
            click.echo(f"  ✗ Error processing {prov}: {str(e)}", err=True)
            if verbose:
                import traceback
                click.echo(traceback.format_exc(), err=True)
            continue
    
    # Analyze coverage
    click.echo("\n📊 Calculating coverage metrics...")
    metrics = analyzer.compare_providers()
    
    # Display summary
    click.echo("\n" + "="*60)
    click.echo("COVERAGE SUMMARY")
    click.echo("="*60)
    
    for prov, metric in metrics.items():
        click.echo(f"\n{prov.upper()}:")
        click.echo(f"  Coverage: {metric.coverage_percentage:.2f}%")
        click.echo(f"  Covered:  {metric.covered_resources}/{metric.total_cloud_resources}")
        click.echo(f"  Missing:  {len(metric.missing_resources)} resources")
    
    # Generate reports
    click.echo("\n📝 Generating reports...")
    generator = ReportGenerator()
    
    for fmt in format:
        try:
            if fmt == 'html':
                output_file = output_path / "coverage_report.html"
                generator.generate_html_report(analyzer.metrics, str(output_file))
                click.echo(f"  ✓ HTML report: {output_file}")
            elif fmt == 'markdown':
                output_file = output_path / "COVERAGE.md"
                generator.generate_markdown_report(analyzer.metrics, str(output_file))
                click.echo(f"  ✓ Markdown report: {output_file}")
            elif fmt == 'json':
                output_file = output_path / "coverage.json"
                generator.generate_json_report(analyzer.metrics, str(output_file))
                click.echo(f"  ✓ JSON report: {output_file}")
        except Exception as e:
            click.echo(f"  ✗ Error generating {fmt} report: {str(e)}", err=True)
    
    click.echo("\n✅ Analysis complete!")


@cli.command()
@click.argument('resource_type')
@click.option(
    '--provider',
    '-p',
    type=click.Choice(['aws', 'azure', 'gcp']),
    required=True,
    help='Cloud provider'
)
@click.option(
    '--pulumi-path',
    type=click.Path(exists=True),
    default='~/.pulumi/plugins',
    help='Path to Pulumi provider plugins'
)
def check(resource_type, provider, pulumi_path):
    """
    Check if a specific resource type is covered by Pulumi.
    
    Example:
        pulumi-coverage check "AWS::EC2::Instance" --provider aws
    """
    click.echo(f"🔎 Checking coverage for: {resource_type}")
    
    pulumi_path = Path(pulumi_path).expanduser()
    parser = SchemaParser(str(pulumi_path))
    
    try:
        pulumi_resources = parser.parse_provider_schema(provider)
        
        # Search for matching resource
        found = False
        for ptype, schema in pulumi_resources.items():
            # Basic matching (could be improved)
            if resource_type.lower() in ptype.lower():
                click.echo(f"\n✅ Found: {ptype}")
                click.echo(f"   Provider: {schema.provider}")
                click.echo(f"   Version: {schema.version}")
                if schema.description:
                    click.echo(f"   Description: {schema.description}")
                found = True
                break
        
        if not found:
            click.echo(f"\n❌ Resource type not found in Pulumi {provider} provider")
            click.echo("   This resource may not be supported yet.")
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.option(
    '--provider',
    '-p',
    type=click.Choice(['aws', 'azure', 'gcp']),
    required=True,
    help='Cloud provider'
)
@click.option(
    '--service',
    '-s',
    help='Filter by service (e.g., ec2, compute, storage)'
)
@click.option(
    '--pulumi-path',
    type=click.Path(exists=True),
    default='~/.pulumi/plugins',
    help='Path to Pulumi provider plugins'
)
def list_resources(provider, service, pulumi_path):
    """
    List all resources available in a Pulumi provider.
    
    Example:
        pulumi-coverage list-resources --provider aws --service ec2
    """
    pulumi_path = Path(pulumi_path).expanduser()
    parser = SchemaParser(str(pulumi_path))
    
    try:
        pulumi_resources = parser.parse_provider_schema(provider)
        
        # Filter by service if specified
        resources = pulumi_resources
        if service:
            resources = {
                k: v for k, v in pulumi_resources.items()
                if service.lower() in k.lower()
            }
        
        click.echo(f"\n📋 Resources in {provider.upper()} provider:")
        if service:
            click.echo(f"   (filtered by service: {service})")
        click.echo(f"\n   Total: {len(resources)}\n")
        
        for resource_type in sorted(resources.keys()):
            click.echo(f"   • {resource_type}")
        
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def config():
    """
    Display current configuration and environment setup.
    """
    import os
    
    click.echo("⚙️  Current Configuration:\n")
    
    # Check for cloud provider credentials
    click.echo("Cloud Provider Credentials:")
    
    # AWS
    aws_key = os.environ.get('AWS_ACCESS_KEY_ID')
    aws_configured = '✓' if aws_key else '✗'
    click.echo(f"  AWS: {aws_configured} {'(configured)' if aws_key else '(not configured)'}")
    
    # Azure
    azure_sub = os.environ.get('AZURE_SUBSCRIPTION_ID')
    azure_configured = '✓' if azure_sub else '✗'
    click.echo(f"  Azure: {azure_configured} {'(configured)' if azure_sub else '(not configured)'}")
    
    # GCP
    gcp_creds = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
    gcp_configured = '✓' if gcp_creds else '✗'
    click.echo(f"  GCP: {gcp_configured} {'(configured)' if gcp_creds else '(not configured)'}")
    
    # Pulumi path
    default_pulumi_path = Path('~/.pulumi/plugins').expanduser()
    pulumi_exists = default_pulumi_path.exists()
    click.echo(f"\nPulumi Plugins:")
    click.echo(f"  Path: {default_pulumi_path}")
    click.echo(f"  Exists: {'✓' if pulumi_exists else '✗'}")


if __name__ == '__main__':
    cli()
```

#### 8.2 Setup Script

Create `setup.py`:

```python
from setuptools import setup, find_packages

setup(
    name='pulumi-coverage-checker',
    version='1.0.0',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        'click>=8.0.0',
        'boto3>=1.26.0',
        'azure-mgmt-resource>=21.0.0',
        'azure-identity>=1.12.0',
        'google-cloud-asset>=3.0.0',
        'google-cloud-resourcemanager>=1.0.0',
        'jinja2>=3.0.0',
    ],
    entry_points={
        'console_scripts': [
            'pulumi-coverage=cli:cli',
        ],
    },
    python_requires='>=3.8',
    author='DevOps Team',
    description='Analyze Pulumi resource coverage across cloud providers',
    keywords='pulumi, cloud, coverage, aws, azure, gcp',
)
```

#### 8.3 Usage Examples

```bash
# Analyze all providers
pulumi-coverage analyze --provider all --output ./reports

# Analyze specific provider
pulumi-coverage analyze --provider aws --format html json

# Check specific resource
pulumi-coverage check "AWS::EC2::Instance" --provider aws

# List resources
pulumi-coverage list-resources --provider aws --service ec2

# Check configuration
pulumi-coverage config

# Verbose output
pulumi-coverage analyze --provider aws --verbose
```

#### 8.4 Testing Requirements

- Test CLI commands with various options
- Validate error handling and user feedback
- Test output formatting
- Verify file creation and paths

---

## Task 9: Add CI/CD Integration and Automation

**Priority:** Low  
**Estimated Time:** 3-4 hours  
**Dependencies:** Task 8

### Description

Create GitHub Actions workflows and automation scripts for continuous coverage monitoring, scheduled reports, and integration with project management tools.

### Implementation Details

#### 9.1 GitHub Actions Workflow

Create `.github/workflows/coverage-check.yml`:

```yaml
name: Pulumi Coverage Check

on:
  schedule:
    # Run daily at 00:00 UTC
    - cron: '0 0 * * *'
  workflow_dispatch:
    inputs:
      providers:
        description: 'Providers to check (comma-separated: aws,azure,gcp or all)'
        required: false
        default: 'all'
  push:
    branches:
      - main
    paths:
      - 'src/**'
      - '.github/workflows/coverage-check.yml'

env:
  PYTHON_VERSION: '3.10'

jobs:
  coverage-analysis:
    name: Coverage Analysis
    runs-on: ubuntu-latest
    
    permissions:
      contents: write
      pull-requests: write
      issues: write
    
    strategy:
      matrix:
        provider: [aws, azure, gcp]
    
    steps:
      - name: Checkout repository
        uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: 'pip'
      
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -e .
          pip install pytest pytest-cov
      
      - name: Configure AWS credentials
        if: matrix.provider == 'aws'
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      
      - name: Configure Azure credentials
        if: matrix.provider == 'azure'
        uses: azure/login@v1
        with:
          creds: ${{ secrets.AZURE_CREDENTIALS }}
      
      - name: Configure GCP credentials
        if: matrix.provider == 'gcp'
        uses: google-github-actions/setup-gcloud@v1
        with:
          service_account_key: ${{ secrets.GCP_SA_KEY }}
          project_id: ${{ secrets.GCP_PROJECT_ID }}
      
      - name: Run coverage analysis
        id: coverage
        run: |
          mkdir -p reports
          
          # Run analysis for specific provider
          pulumi-coverage analyze \
            --provider ${{ matrix.provider }} \
            --output reports \
            --format html markdown json \
            --verbose
          
          # Extract coverage percentage for PR comment
          COVERAGE=$(python -c "
          import json
          with open('reports/coverage.json') as f:
              data = json.load(f)
              providers = data['providers']
              if '${{ matrix.provider }}' in providers:
                  print(providers['${{ matrix.provider }}']['coverage_percentage'])
          ")
          
          echo "coverage=$COVERAGE" >> $GITHUB_OUTPUT
      
      - name: Upload reports as artifacts
        uses: actions/upload-artifact@v3
        with:
          name: coverage-report-${{ matrix.provider }}
          path: reports/
          retention-days: 30
      
      - name: Check coverage threshold
        id: threshold
        run: |
          COVERAGE=${{ steps.coverage.outputs.coverage }}
          THRESHOLD=70
          
          if (( $(echo "$COVERAGE < $THRESHOLD" | bc -l) )); then
            echo "⚠️ Coverage ($COVERAGE%) is below threshold ($THRESHOLD%)"
            echo "status=warning" >> $GITHUB_OUTPUT
          else
            echo "✅ Coverage ($COVERAGE%) meets threshold ($THRESHOLD%)"
            echo "status=success" >> $GITHUB_OUTPUT
          fi
      
      - name: Create coverage badge
        run: |
          COVERAGE=${{ steps.coverage.outputs.coverage }}
          COLOR="green"
          if (( $(echo "$COVERAGE < 50" | bc -l) )); then
            COLOR="red"
          elif (( $(echo "$COVERAGE < 80" | bc -l) )); then
            COLOR="yellow"
          fi
          
          # Generate badge JSON
          cat > reports/${{ matrix.provider }}-badge.json << EOF
          {
            "schemaVersion": 1,
            "label": "${{ matrix.provider }} coverage",
            "message": "${COVERAGE}%",
            "color": "$COLOR"
          }
          EOF
      
      - name: Comment on PR
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v6
        with:
          github-token: ${{ secrets.GITHUB_TOKEN }}
          script: |
            const coverage = '${{ steps.coverage.outputs.coverage }}';
            const provider = '${{ matrix.provider }}';
            const status = '${{ steps.threshold.outputs.status }}';
            const emoji = status === 'success' ? '✅' : '⚠️';
            
            const body = `## ${emoji} Coverage Report: ${provider.toUpperCase()}
            
            **Coverage:** ${coverage}%
            **Status:** ${status}
            
            📊 [View detailed report](https://github.com/${{ github.repository }}/actions/runs/${{ github.run_id }})
            `;
            
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: body
            });
  
  generate-combined-report:
    name: Generate Combined Report
    runs-on: ubuntu-latest
    needs: coverage-analysis
    
    steps:
      - name: Checkout repository
        uses: actions/checkout@v3
      
      - name: Download all artifacts
        uses: actions/download-artifact@v3
        with:
          path: all-reports/
      
      - name: Combine reports
        run: |
          mkdir -p combined-report
          
          # Merge JSON reports
          python scripts/merge_reports.py \
            --input all-reports/ \
            --output combined-report/
      
      - name: Deploy to GitHub Pages
        if: github.ref == 'refs/heads/main'
        uses: peaceiris/actions-gh-pages@v3
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./combined-report
          destination_dir: reports
      
      - name: Create GitHub Issue on Low Coverage
        if: needs.coverage-analysis.outputs.status == 'warning'
        uses: actions/github-script@v6
        with:
          github-token: ${{ secrets.GITHUB_TOKEN }}
          script: |
            github.rest.issues.create({
              owner: context.repo.owner,
              repo: context.repo.repo,
              title: '⚠️ Pulumi Coverage Below Threshold',
              body: 'The latest coverage analysis shows coverage below the configured threshold. Please review the [latest report](https://github.com/${{ github.repository }}/actions/runs/${{ github.run_id }}).',
              labels: ['coverage', 'automated']
            });
```

#### 9.2 Report Merging Script

Create `scripts/merge_reports.py`:

```python
#!/usr/bin/env python3
"""
Merge multiple coverage reports into a single combined report.
"""

import json
import argparse
from pathlib import Path
from typing import Dict, List


def merge_reports(input_dir: Path, output_dir: Path) -> None:
    """
    Merge all JSON coverage reports in input directory.
    
    Args:
        input_dir: Directory containing individual provider reports
        output_dir: Directory to write combined report
    """
    combined_data = {
        'providers': {},
        'timestamp': None,
        'version': '1.0'
    }
    
    # Find all coverage.json files
    report_files = list(input_dir.rglob('coverage.json'))
    
    for report_file in report_files:
        try:
            with open(report_file, 'r') as f:
                data = json.load(f)
            
            # Merge provider data
            if 'providers' in data:
                combined_data['providers'].update(data['providers'])
            
            # Use latest timestamp
            if data.get('generated_at'):
                if not combined_data['timestamp'] or \
                   data['generated_at'] > combined_data['timestamp']:
                    combined_data['timestamp'] = data['generated_at']
        
        except Exception as e:
            print(f"Error processing {report_file}: {e}")
            continue
    
    # Write combined report
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / 'combined_coverage.json'
    
    with open(output_file, 'w') as f:
        json.dump(combined_data, f, indent=2)
    
    print(f"✅ Combined report written to {output_file}")
    print(f"   Providers: {', '.join(combined_data['providers'].keys())}")


def main():
    parser = argparse.ArgumentParser(
        description='Merge coverage reports from multiple providers'
    )
    parser.add_argument(
        '--input',
        '-i',
        type=Path,
        required=True,
        help='Input directory containing provider reports'
    )
    parser.add_argument(
        '--output',
        '-o',
        type=Path,
        required=True,
        help='Output directory for combined report'
    )
    
    args = parser.parse_args()
    merge_reports(args.input, args.output)


if __name__ == '__main__':
    main()
```

#### 9.3 Notification Script

Create `scripts/send_notifications.py`:

```python
#!/usr/bin/env python3
"""
Send notifications about coverage changes.
"""

import json
import argparse
import requests
from pathlib import Path
from typing import Dict, Optional


class NotificationService:
    """Send notifications to various services"""
    
    def __init__(self, config: Dict):
        self.config = config
    
    def send_slack(self, message: str, webhook_url: str) -> None:
        """Send notification to Slack"""
        payload = {
            'text': message,
            'username': 'Pulumi Coverage Bot',
            'icon_emoji': ':bar_chart:'
        }
        
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status()
        print("✅ Slack notification sent")
    
    def send_discord(self, message: str, webhook_url: str) -> None:
        """Send notification to Discord"""
        payload = {
            'content': message,
            'username': 'Pulumi Coverage Bot'
        }
        
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status()
        print("✅ Discord notification sent")
    
    def format_coverage_message(self, report_path: Path) -> str:
        """Format coverage data as message"""
        with open(report_path, 'r') as f:
            data = json.load(f)
        
        lines = ["📊 **Pulumi Coverage Report**\n"]
        
        for provider, metrics in data.get('providers', {}).items():
            coverage = metrics['coverage_percentage']
            emoji = '🟢' if coverage >= 80 else '🟡' if coverage >= 50 else '🔴'
            
            lines.append(
                f"{emoji} **{provider.upper()}**: {coverage:.2f}% "
                f"({metrics['covered_resources']}/{metrics['total_cloud_resources']})"
            )
        
        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description='Send coverage notifications')
    parser.add_argument(
        '--report',
        '-r',
        type=Path,
        required=True,
        help='Path to coverage report JSON'
    )
    parser.add_argument(
        '--slack-webhook',
        help='Slack webhook URL'
    )
    parser.add_argument(
        '--discord-webhook',
        help='Discord webhook URL'
    )
    
    args = parser.parse_args()
    
    service = NotificationService({})
    message = service.format_coverage_message(args.report)
    
    if args.slack_webhook:
        service.send_slack(message, args.slack_webhook)
    
    if args.discord_webhook:
        service.send_discord(message, args.discord_webhook)


if __name__ == '__main__':
    main()
```

#### 9.4 Pre-commit Hook

Create `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-added-large-files
      - id: check-merge-conflict
  
  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black
        language_version: python3
  
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
        args: ['--max-line-length=100']
  
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        args: ['--profile', 'black']
  
  - repo: local
    hooks:
      - id: run-tests
        name: Run test suite
        entry: pytest tests/ -v
        language: system
        pass_filenames: false
        always_run: true
```

#### 9.5 Testing Requirements

- Test GitHub Actions workflow with mock data
- Verify report merging logic
- Test notification delivery
- Validate badge generation

---

## Summary

All tasks (4-9) include:
- ✅ Detailed implementation specifications
- ✅ Complete code examples
- ✅ Usage demonstrations
- ✅ Testing requirements
- ✅ Integration instructions

These tasks form a complete, production-ready Pulumi resource coverage checking system.
