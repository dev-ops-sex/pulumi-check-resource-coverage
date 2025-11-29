"""
Task data structure for storing extracted task information.
"""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime


class Priority(Enum):
    """Task priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TaskStatus(Enum):
    """Task status values."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    DONE = "done"


@dataclass
class Task:
    """
    Structured task information extracted from browser snapshot.
    
    Attributes:
        title: Task title/name
        description: Detailed task description
        priority: Task priority (low, medium, high, critical)
        effort_points: Story points or effort estimation
        dependencies: List of task IDs this task depends on
        implementation_details: Technical implementation notes
        status: Current task status
        tags: Additional tags/labels
        created_at: Task creation timestamp
        metadata: Additional metadata from the source
    """
    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    effort_points: Optional[int] = None
    dependencies: List[str] = field(default_factory=list)
    implementation_details: str = ""
    status: TaskStatus = TaskStatus.TODO
    tags: List[str] = field(default_factory=list)
    created_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary format."""
        return {
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
            "effort_points": self.effort_points,
            "dependencies": self.dependencies,
            "implementation_details": self.implementation_details,
            "status": self.status.value,
            "tags": self.tags,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        """Create task from dictionary."""
        task_data = data.copy()
        
        # Convert priority string to enum
        if isinstance(task_data.get("priority"), str):
            task_data["priority"] = Priority(task_data["priority"])
        
        # Convert status string to enum
        if isinstance(task_data.get("status"), str):
            task_data["status"] = TaskStatus(task_data["status"])
        
        # Parse datetime if present
        if task_data.get("created_at"):
            if isinstance(task_data["created_at"], str):
                task_data["created_at"] = datetime.fromisoformat(task_data["created_at"])
        
        return cls(**task_data)


@dataclass
class TaskCollection:
    """Collection of tasks with metadata."""
    tasks: List[Task] = field(default_factory=list)
    source: str = ""
    extracted_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert task collection to dictionary format."""
        return {
            "tasks": [task.to_dict() for task in self.tasks],
            "source": self.source,
            "extracted_at": self.extracted_at.isoformat(),
            "count": len(self.tasks)
        }
    
    def add_task(self, task: Task):
        """Add a task to the collection."""
        self.tasks.append(task)
    
    def get_by_priority(self, priority: Priority) -> List[Task]:
        """Get all tasks with specified priority."""
        return [task for task in self.tasks if task.priority == priority]
    
    def get_by_status(self, status: TaskStatus) -> List[Task]:
        """Get all tasks with specified status."""
        return [task for task in self.tasks if task.status == status]
