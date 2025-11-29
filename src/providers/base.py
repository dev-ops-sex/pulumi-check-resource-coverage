"""Base class for cloud provider clients - Task 5"""

from abc import ABC, abstractmethod
from typing import List, Dict


class CloudProviderClient(ABC):
    """Base class for cloud provider clients"""
    
    @abstractmethod
    def fetch_all_resource_types(self) -> List[Dict]:
        """Fetch all resource types from the provider"""
        pass
    
    @abstractmethod
    def get_resource_schema(self, resource_type: str) -> Dict:
        """Get schema for a specific resource type"""
        pass
    
    @abstractmethod
    def list_service_resources(self, service: str) -> List[str]:
        """List resources for a specific service"""
        pass
