"""AWS resource fetcher - Task 5"""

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
