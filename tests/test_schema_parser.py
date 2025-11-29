"""Tests for schema parser - Task 4"""

import pytest
import json
from pathlib import Path
from unittest.mock import Mock, patch, mock_open

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from schema_parser import SchemaParser, ResourceSchema


@pytest.fixture
def sample_schema():
    """Sample Pulumi schema data"""
    return {
        "version": "1.0.0",
        "resources": {
            "aws:ec2/instance:Instance": {
                "description": "Provides an EC2 instance resource",
                "properties": {
                    "ami": {"type": "string"},
                    "instanceType": {"type": "string"},
                    "tags": {"type": "object"}
                },
                "required": ["ami", "instanceType"]
            },
            "aws:s3/bucket:Bucket": {
                "description": "Provides an S3 bucket resource",
                "properties": {
                    "bucket": {"type": "string"},
                    "acl": {"type": "string"}
                },
                "required": ["bucket"]
            }
        }
    }


def test_schema_parser_initialization():
    """Test parser initialization"""
    parser = SchemaParser("/tmp/test")
    assert parser.provider_path == Path("/tmp/test")
    assert parser.schemas == {}


def test_extract_resources(sample_schema):
    """Test resource extraction from schema"""
    parser = SchemaParser("/tmp/test")
    resources = parser._extract_resources(sample_schema, "aws")
    
    assert len(resources) == 2
    assert "aws:ec2/instance:Instance" in resources
    assert "aws:s3/bucket:Bucket" in resources
    
    # Check EC2 instance schema
    ec2_schema = resources["aws:ec2/instance:Instance"]
    assert ec2_schema.provider == "aws"
    assert ec2_schema.resource_type == "aws:ec2/instance:Instance"
    assert len(ec2_schema.properties) == 3
    assert ec2_schema.required_properties == ["ami", "instanceType"]


def test_compare_schemas():
    """Test schema comparison"""
    parser = SchemaParser("/tmp/test")
    
    schema1 = ResourceSchema(
        provider="aws",
        resource_type="test",
        properties={"prop1": "value1", "prop2": "value2"},
        required_properties=[],
        description="Test",
        version="1.0"
    )
    
    schema2 = ResourceSchema(
        provider="aws",
        resource_type="test",
        properties={"prop2": "value2_modified", "prop3": "value3"},
        required_properties=[],
        description="Test",
        version="1.0"
    )
    
    differences = parser.compare_schemas(schema1, schema2)
    
    assert "prop3" in differences['added_properties']
    assert "prop1" in differences['removed_properties']
    assert "prop2" in differences['modified_properties']
