"""Azure resource fetcher - Task 5"""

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
