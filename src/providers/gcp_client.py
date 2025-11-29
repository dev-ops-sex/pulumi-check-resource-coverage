"""GCP resource fetcher - Task 5"""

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
