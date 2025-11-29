"""Tests for coverage analyzer - Task 6"""

import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from coverage_analyzer import CoverageAnalyzer, CoverageMetrics


def test_coverage_analyzer_initialization():
    """Test analyzer initialization"""
    analyzer = CoverageAnalyzer()
    assert analyzer.pulumi_resources == {}
    assert analyzer.cloud_resources == {}
    assert analyzer.metrics == {}


def test_load_pulumi_resources():
    """Test loading Pulumi resources"""
    analyzer = CoverageAnalyzer()
    
    resources = {
        "aws:ec2/instance:Instance": {},
        "aws:s3/bucket:Bucket": {}
    }
    
    analyzer.load_pulumi_resources("aws", resources)
    
    assert "aws" in analyzer.pulumi_resources
    assert len(analyzer.pulumi_resources["aws"]) == 2


def test_load_cloud_resources():
    """Test loading cloud resources"""
    analyzer = CoverageAnalyzer()
    
    resources = ["AWS::EC2::Instance", "AWS::S3::Bucket", "AWS::Lambda::Function"]
    
    analyzer.load_cloud_resources("aws", resources)
    
    assert "aws" in analyzer.cloud_resources
    assert len(analyzer.cloud_resources["aws"]) == 3


def test_normalize_resource_name():
    """Test resource name normalization"""
    analyzer = CoverageAnalyzer()
    
    # AWS CloudFormation format
    assert analyzer._normalize_resource_name("AWS::EC2::Instance") == "ec2:instance"
    
    # Pulumi format
    assert analyzer._normalize_resource_name("aws:ec2/instance:Instance") == "ec2:instance"
    
    # Azure format
    assert analyzer._normalize_resource_name("Microsoft.Compute/virtualMachines") == "compute:virtualmachines"


def test_analyze_coverage():
    """Test coverage analysis"""
    analyzer = CoverageAnalyzer()
    
    # Load Pulumi resources
    pulumi_resources = {
        "aws:ec2/instance:Instance": {},
        "aws:s3/bucket:Bucket": {}
    }
    analyzer.load_pulumi_resources("aws", pulumi_resources)
    
    # Load cloud resources (superset)
    cloud_resources = [
        "AWS::EC2::Instance",
        "AWS::S3::Bucket",
        "AWS::Lambda::Function",
        "AWS::DynamoDB::Table"
    ]
    analyzer.load_cloud_resources("aws", cloud_resources)
    
    # Analyze
    metrics = analyzer.analyze_coverage("aws")
    
    assert metrics.provider == "aws"
    assert metrics.total_cloud_resources == 4
    assert metrics.total_pulumi_resources == 2
    assert metrics.covered_resources == 2
    assert metrics.coverage_percentage == 50.0
    assert len(metrics.missing_resources) == 2


def test_coverage_metrics_calculation():
    """Test coverage percentage calculation"""
    metrics = CoverageMetrics(
        provider="aws",
        total_cloud_resources=100,
        total_pulumi_resources=80,
        covered_resources=75
    )
    
    metrics.calculate_percentage()
    
    assert metrics.coverage_percentage == 75.0


def test_service_breakdown():
    """Test service-level breakdown"""
    analyzer = CoverageAnalyzer()
    
    pulumi_set = {"ec2:instance", "s3:bucket"}
    cloud_set = {"ec2:instance", "ec2:volume", "s3:bucket", "lambda:function"}
    
    breakdown = analyzer._calculate_service_breakdown(pulumi_set, cloud_set)
    
    assert "ec2" in breakdown
    assert "s3" in breakdown
    assert "lambda" in breakdown
    
    assert breakdown["ec2"]["total"] == 2
    assert breakdown["ec2"]["covered"] == 1
    assert breakdown["s3"]["coverage_percentage"] == 100.0
    assert breakdown["lambda"]["coverage_percentage"] == 0.0
