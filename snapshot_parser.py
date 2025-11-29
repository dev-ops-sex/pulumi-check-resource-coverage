"""
Parser for extracting structured task information from browser snapshots.
Supports HTML and JSON formats from Perplexity and similar sources.
"""
import json
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
from bs4 import BeautifulSoup
from datetime import datetime

from task_structure import Task, TaskCollection, Priority, TaskStatus


class SnapshotParser:
    """Parser for extracting task data from browser snapshots."""
    
    # Common patterns for extracting task information
    PRIORITY_KEYWORDS = {
        "critical": Priority.CRITICAL,
        "high": Priority.HIGH,
        "medium": Priority.MEDIUM,
        "low": Priority.LOW,
        "p0": Priority.CRITICAL,
        "p1": Priority.HIGH,
        "p2": Priority.MEDIUM,
        "p3": Priority.LOW,
    }
    
    EFFORT_PATTERNS = [
        r"effort[:\s]+(\d+)",
        r"points?[:\s]+(\d+)",
        r"story points?[:\s]+(\d+)",
        r"sp[:\s]+(\d+)",
        r"(\d+)\s*points?",
    ]
    
    STATUS_KEYWORDS = {
        "todo": TaskStatus.TODO,
        "to do": TaskStatus.TODO,
        "to_do": TaskStatus.TODO,
        "in progress": TaskStatus.IN_PROGRESS,
        "in-progress": TaskStatus.IN_PROGRESS,
        "in_progress": TaskStatus.IN_PROGRESS,
        "blocked": TaskStatus.BLOCKED,
        "done": TaskStatus.DONE,
        "completed": TaskStatus.DONE,
    }
    
    def __init__(self):
        """Initialize the parser."""
        self.tasks = TaskCollection()
    
    def parse_file(self, file_path: str) -> TaskCollection:
        """
        Parse a browser snapshot file.
        
        Args:
            file_path: Path to the snapshot file
            
        Returns:
            TaskCollection containing extracted tasks
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Snapshot file not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Determine file type and parse accordingly
        if file_path.endswith('.json'):
            return self.parse_json(content, source=file_path)
        elif file_path.endswith(('.html', '.htm')):
            return self.parse_html(content, source=file_path)
        else:
            # Try to detect format from content
            try:
                json.loads(content)
                return self.parse_json(content, source=file_path)
            except json.JSONDecodeError:
                return self.parse_html(content, source=file_path)
    
    def parse_json(self, content: str, source: str = "") -> TaskCollection:
        """
        Parse JSON snapshot data.
        
        Args:
            content: JSON string content
            source: Source file path
            
        Returns:
            TaskCollection containing extracted tasks
        """
        data = json.loads(content)
        collection = TaskCollection(source=source)
        
        # Handle different JSON structures
        if isinstance(data, list):
            tasks_data = data
        elif isinstance(data, dict):
            # Look for common task array keys
            tasks_data = (
                data.get("tasks") or 
                data.get("items") or 
                data.get("todos") or 
                [data]  # Single task object
            )
        else:
            tasks_data = []
        
        for task_data in tasks_data:
            task = self._extract_task_from_dict(task_data)
            if task:
                collection.add_task(task)
        
        return collection
    
    def parse_html(self, content: str, source: str = "") -> TaskCollection:
        """
        Parse HTML snapshot data.
        
        Args:
            content: HTML string content
            source: Source file path
            
        Returns:
            TaskCollection containing extracted tasks
        """
        soup = BeautifulSoup(content, 'html.parser')
        collection = TaskCollection(source=source)
        
        # Try multiple strategies to find tasks
        
        # Strategy 1: Look for common task container patterns
        task_containers = (
            soup.find_all(['div', 'li', 'article'], class_=re.compile(r'task|item|todo', re.I)) or
            soup.find_all(['div', 'li', 'article'], attrs={'data-task': True}) or
            soup.find_all(['div', 'li', 'article'], id=re.compile(r'task-\d+', re.I))
        )
        
        if task_containers:
            for container in task_containers:
                task = self._extract_task_from_html_element(container)
                if task:
                    collection.add_task(task)
        else:
            # Strategy 2: Look for structured content sections
            # This handles cases like Perplexity's conversation format
            task = self._extract_task_from_document(soup)
            if task:
                collection.add_task(task)
        
        return collection
    
    def _extract_task_from_dict(self, data: Dict[str, Any]) -> Optional[Task]:
        """Extract task from dictionary data."""
        if not isinstance(data, dict):
            return None
        
        # Extract title (try various keys)
        title = (
            data.get("title") or 
            data.get("name") or 
            data.get("summary") or 
            data.get("heading") or
            ""
        ).strip()
        
        if not title:
            return None
        
        # Extract description
        description = (
            data.get("description") or 
            data.get("details") or 
            data.get("body") or
            data.get("content") or
            ""
        ).strip()
        
        # Extract priority
        priority = self._extract_priority(
            data.get("priority", "") or data.get("importance", "")
        )
        
        # Extract effort points
        effort_points = (
            data.get("effort_points") or 
            data.get("points") or 
            data.get("story_points")
        )
        
        # If not found directly, try extracting from text
        if effort_points is None:
            effort_points = self._extract_effort_points(description)
        elif not isinstance(effort_points, int):
            try:
                effort_points = int(effort_points)
            except (ValueError, TypeError):
                effort_points = None
        
        # Extract dependencies
        dependencies = data.get("dependencies", [])
        if isinstance(dependencies, str):
            dependencies = [d.strip() for d in dependencies.split(",") if d.strip()]
        elif not isinstance(dependencies, list):
            dependencies = []
        
        # Extract implementation details
        implementation_details = (
            data.get("implementation_details") or
            data.get("implementation") or
            data.get("technical_details") or
            ""
        ).strip()
        
        # Extract status
        status = self._extract_status(data.get("status", ""))
        
        # Extract tags
        tags = data.get("tags", [])
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",") if t.strip()]
        elif not isinstance(tags, list):
            tags = []
        
        # Create task
        return Task(
            title=title,
            description=description,
            priority=priority,
            effort_points=effort_points,
            dependencies=dependencies,
            implementation_details=implementation_details,
            status=status,
            tags=tags,
            created_at=datetime.now(),
            metadata={"raw_data": data}
        )
    
    def _extract_task_from_html_element(self, element) -> Optional[Task]:
        """Extract task from HTML element."""
        # Extract title
        title_elem = (
            element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']) or
            element.find(class_=re.compile(r'title|heading|name', re.I))
        )
        title = title_elem.get_text(strip=True) if title_elem else ""
        
        if not title:
            # Try to get first line as title
            text = element.get_text(strip=True)
            title = text.split('\n')[0][:100] if text else ""
        
        if not title:
            return None
        
        # Extract full text for parsing
        full_text = element.get_text(separator='\n', strip=True)
        
        # Extract description (text after title)
        description = full_text.replace(title, "", 1).strip()
        
        # Extract priority from text or attributes
        priority = self._extract_priority(
            element.get('data-priority', '') or 
            full_text
        )
        
        # Extract effort points
        effort_points = self._extract_effort_points(full_text)
        
        # Extract dependencies
        dependencies = self._extract_dependencies(full_text)
        
        # Extract implementation details
        implementation_details = self._extract_implementation_details(element, full_text)
        
        # Extract status
        status = self._extract_status(
            element.get('data-status', '') or 
            full_text
        )
        
        return Task(
            title=title,
            description=description,
            priority=priority,
            effort_points=effort_points,
            dependencies=dependencies,
            implementation_details=implementation_details,
            status=status,
            created_at=datetime.now(),
            metadata={"html_element": str(element)[:500]}
        )
    
    def _extract_task_from_document(self, soup) -> Optional[Task]:
        """Extract single task from entire document."""
        # Get title from page title or first heading
        title_elem = soup.find('title') or soup.find(['h1', 'h2'])
        title = title_elem.get_text(strip=True) if title_elem else "Untitled Task"
        
        # Get main content
        main_content = soup.find(['main', 'article']) or soup.find('body') or soup
        full_text = main_content.get_text(separator='\n', strip=True)
        
        # Extract all components
        return Task(
            title=title,
            description=full_text[:1000],  # First 1000 chars
            priority=self._extract_priority(full_text),
            effort_points=self._extract_effort_points(full_text),
            dependencies=self._extract_dependencies(full_text),
            implementation_details=self._extract_implementation_details(main_content, full_text),
            status=self._extract_status(full_text),
            created_at=datetime.now(),
            metadata={"source_type": "full_document"}
        )
    
    def _extract_priority(self, text: str) -> Priority:
        """Extract priority from text."""
        text_lower = str(text).lower()
        for keyword, priority in self.PRIORITY_KEYWORDS.items():
            if keyword in text_lower:
                return priority
        return Priority.MEDIUM
    
    def _extract_effort_points(self, text: str) -> Optional[int]:
        """Extract effort points from text."""
        for pattern in self.EFFORT_PATTERNS:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1))
                except (ValueError, IndexError):
                    continue
        return None
    
    def _extract_status(self, text: str) -> TaskStatus:
        """Extract status from text."""
        text_lower = str(text).lower()
        for keyword, status in self.STATUS_KEYWORDS.items():
            if keyword in text_lower:
                return status
        return TaskStatus.TODO
    
    def _extract_dependencies(self, text: str) -> List[str]:
        """Extract dependencies from text."""
        dependencies = []
        
        # Look for dependency patterns
        patterns = [
            r"depends on[:\s]+([^\n]+)",
            r"dependencies[:\s]+([^\n]+)",
            r"requires[:\s]+([^\n]+)",
            r"blocked by[:\s]+([^\n]+)",
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                # Split by common separators
                deps = re.split(r'[,;]|\sand\s', match)
                dependencies.extend([d.strip() for d in deps if d.strip()])
        
        return list(set(dependencies))  # Remove duplicates
    
    def _extract_implementation_details(self, element, text: str) -> str:
        """Extract implementation details from text."""
        details = []
        
        # Look for code blocks
        if hasattr(element, 'find_all'):
            code_blocks = element.find_all(['code', 'pre'])
            for block in code_blocks:
                details.append(block.get_text(strip=True))
        
        # Look for implementation section
        patterns = [
            r"implementation[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)",
            r"technical details?[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)",
            r"approach[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)",
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            details.extend(matches)
        
        return "\n\n".join(details) if details else ""


def extract_tasks(file_path: str) -> TaskCollection:
    """
    Convenience function to extract tasks from a snapshot file.
    
    Args:
        file_path: Path to the browser snapshot file
        
    Returns:
        TaskCollection containing extracted tasks
    """
    parser = SnapshotParser()
    return parser.parse_file(file_path)
