"""CLI interface - Task 8"""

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
    
    # Determine providers to check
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
