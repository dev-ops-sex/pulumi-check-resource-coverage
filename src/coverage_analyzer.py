"""Coverage analysis engine - Task 6"""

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
