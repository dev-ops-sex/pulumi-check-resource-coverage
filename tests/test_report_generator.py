"""Tests for report generator - Task 7"""

import pytest
import json
from pathlib import Path
import tempfile

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from report_generator import ReportGenerator


@pytest.fixture
def sample_metrics():
    """Sample coverage metrics"""
    return {
        "aws": {
            "provider": "aws",
            "total_cloud_resources": 100,
            "total_pulumi_resources": 85,
            "covered_resources": 80,
            "coverage_percentage": 80.0,
            "missing_resources": ["lambda:function", "dynamodb:table"],
            "service_breakdown": {
                "ec2": {
                    "total": 10,
                    "covered": 9,
                    "coverage_percentage": 90.0,
                    "missing": ["ec2:placement-group"]
                },
                "s3": {
                    "total": 5,
                    "covered": 5,
                    "coverage_percentage": 100.0,
                    "missing": []
                }
            }
        }
    }


def test_report_generator_initialization():
    """Test generator initialization"""
    generator = ReportGenerator()
    assert generator.template_dir == "templates"


def test_generate_json_report(sample_metrics):
    """Test JSON report generation"""
    generator = ReportGenerator()
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        output_path = f.name
    
    try:
        generator.generate_json_report(sample_metrics, output_path)
        
        # Verify file was created and contains valid JSON
        with open(output_path, 'r') as f:
            data = json.load(f)
        
        assert 'generated_at' in data
        assert 'version' in data
        assert 'providers' in data
        assert 'aws' in data['providers']
        assert data['providers']['aws']['coverage_percentage'] == 80.0
    
    finally:
        Path(output_path).unlink()


def test_build_markdown_report(sample_metrics):
    """Test Markdown report generation"""
    generator = ReportGenerator()
    
    md_content = generator._build_markdown_report(sample_metrics)
    
    assert "# Pulumi Resource Coverage Report" in md_content
    assert "AWS" in md_content
    assert "80.00%" in md_content
    assert "Service-Level Breakdown" in md_content
    assert "ec2" in md_content


def test_generate_summary(sample_metrics):
    """Test summary generation"""
    generator = ReportGenerator()
    
    summary = generator._generate_summary(sample_metrics)
    
    assert summary['total_providers'] == 1
    assert summary['total_cloud_resources'] == 100
    assert summary['total_covered_resources'] == 80
    assert summary['overall_coverage'] == 80.0


def test_prepare_provider_data(sample_metrics):
    """Test provider data preparation"""
    generator = ReportGenerator()
    
    providers = generator._prepare_provider_data(sample_metrics)
    
    assert len(providers) == 1
    assert providers[0]['name'] == 'aws'
    assert providers[0]['coverage_percentage'] == 80.0
    assert len(providers[0]['services']) == 2
