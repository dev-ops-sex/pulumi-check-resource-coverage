"""Report generation system - Task 7"""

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
