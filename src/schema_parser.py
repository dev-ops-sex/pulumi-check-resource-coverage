"""Schema parser for Pulumi provider schemas - Task 4"""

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
