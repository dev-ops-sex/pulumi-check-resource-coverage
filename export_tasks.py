"""
Export tasks to various formats (JSON, CSV, Markdown).
"""
import json
import csv
from pathlib import Path
from typing import List
from task_structure import TaskCollection, Task


class TaskExporter:
    """Export tasks to different formats."""
    
    @staticmethod
    def to_json(collection: TaskCollection, output_path: str, pretty: bool = True):
        """
        Export tasks to JSON file.
        
        Args:
            collection: TaskCollection to export
            output_path: Path to output file
            pretty: Whether to format JSON with indentation
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(
                collection.to_dict(), 
                f, 
                indent=2 if pretty else None,
                ensure_ascii=False
            )
    
    @staticmethod
    def to_csv(collection: TaskCollection, output_path: str):
        """
        Export tasks to CSV file.
        
        Args:
            collection: TaskCollection to export
            output_path: Path to output file
        """
        if not collection.tasks:
            return
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            fieldnames = [
                'title', 'description', 'priority', 'effort_points',
                'dependencies', 'implementation_details', 'status', 'tags'
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for task in collection.tasks:
                task_dict = task.to_dict()
                # Convert lists to strings for CSV
                task_dict['dependencies'] = ', '.join(task_dict.get('dependencies', []))
                task_dict['tags'] = ', '.join(task_dict.get('tags', []))
                writer.writerow({k: task_dict.get(k, '') for k in fieldnames})
    
    @staticmethod
    def to_markdown(collection: TaskCollection, output_path: str):
        """
        Export tasks to Markdown file.
        
        Args:
            collection: TaskCollection to export
            output_path: Path to output file
        """
        lines = [
            f"# Tasks Extracted from {collection.source}",
            f"\nExtracted at: {collection.extracted_at.strftime('%Y-%m-%d %H:%M:%S')}",
            f"\nTotal tasks: {len(collection.tasks)}\n",
            "---\n"
        ]
        
        for i, task in enumerate(collection.tasks, 1):
            lines.append(f"\n## {i}. {task.title}\n")
            lines.append(f"**Priority:** {task.priority.value.upper()}")
            lines.append(f"**Status:** {task.status.value}")
            
            if task.effort_points:
                lines.append(f"**Effort Points:** {task.effort_points}")
            
            if task.dependencies:
                lines.append(f"**Dependencies:** {', '.join(task.dependencies)}")
            
            if task.tags:
                lines.append(f"**Tags:** {', '.join(task.tags)}")
            
            if task.description:
                lines.append(f"\n### Description\n\n{task.description}")
            
            if task.implementation_details:
                lines.append(f"\n### Implementation Details\n\n{task.implementation_details}")
            
            lines.append("\n---\n")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
