#!/usr/bin/env python3
"""
Example usage of the task extraction system.
"""
from snapshot_parser import extract_tasks
from export_tasks import TaskExporter


def main():
    """Main example function."""
    
    # Example 1: Extract from HTML snapshot
    print("=" * 60)
    print("Task Extraction Example")
    print("=" * 60)
    
    # Extract tasks from a snapshot file
    snapshot_file = "browser_snapshot.html"  # Or .json
    
    try:
        print(f"\nExtracting tasks from: {snapshot_file}")
        tasks = extract_tasks(snapshot_file)
        
        print(f"\nExtracted {len(tasks.tasks)} tasks")
        print(f"Source: {tasks.source}")
        print(f"Extracted at: {tasks.extracted_at}")
        
        # Display tasks
        for i, task in enumerate(tasks.tasks, 1):
            print(f"\n{'=' * 60}")
            print(f"Task {i}: {task.title}")
            print(f"{'=' * 60}")
            print(f"Priority: {task.priority.value}")
            print(f"Status: {task.status.value}")
            
            if task.effort_points:
                print(f"Effort Points: {task.effort_points}")
            
            if task.dependencies:
                print(f"Dependencies: {', '.join(task.dependencies)}")
            
            if task.description:
                print(f"\nDescription:\n{task.description[:200]}...")
            
            if task.implementation_details:
                print(f"\nImplementation Details:\n{task.implementation_details[:200]}...")
        
        # Export to different formats
        print(f"\n{'=' * 60}")
        print("Exporting tasks...")
        print(f"{'=' * 60}")
        
        exporter = TaskExporter()
        
        # Export to JSON
        exporter.to_json(tasks, "tasks.json")
        print("✓ Exported to tasks.json")
        
        # Export to CSV
        exporter.to_csv(tasks, "tasks.csv")
        print("✓ Exported to tasks.csv")
        
        # Export to Markdown
        exporter.to_markdown(tasks, "tasks.md")
        print("✓ Exported to tasks.md")
        
        print("\nDone!")
        
    except FileNotFoundError:
        print(f"\nError: Snapshot file '{snapshot_file}' not found.")
        print("\nTo use this script:")
        print("1. Save a browser snapshot as 'browser_snapshot.html' or 'browser_snapshot.json'")
        print("2. Run this script again")
        print("\nOr programmatically create tasks:")
        
        # Example of creating tasks programmatically
        from task_structure import Task, TaskCollection, Priority, TaskStatus
        from datetime import datetime
        
        print("\n" + "=" * 60)
        print("Creating sample tasks programmatically...")
        print("=" * 60)
        
        # Create sample tasks
        collection = TaskCollection(source="Manual Entry")
        
        task1 = Task(
            title="Setup GCP Infrastructure",
            description="Configure GCP project with necessary APIs and permissions",
            priority=Priority.HIGH,
            effort_points=5,
            dependencies=["Project approval", "Budget allocation"],
            implementation_details="1. Create GCP project\n2. Enable APIs\n3. Configure IAM",
            status=TaskStatus.TODO,
            tags=["gcp", "infrastructure", "setup"],
            created_at=datetime.now()
        )
        
        task2 = Task(
            title="Implement Pulumi Resource Coverage Check",
            description="Create script to check which GCP resources are covered by Pulumi",
            priority=Priority.CRITICAL,
            effort_points=8,
            dependencies=["Setup GCP Infrastructure"],
            implementation_details="Use GCP API to list resources and compare with Pulumi docs",
            status=TaskStatus.IN_PROGRESS,
            tags=["pulumi", "gcp", "automation"],
            created_at=datetime.now()
        )
        
        collection.add_task(task1)
        collection.add_task(task2)
        
        print(f"\nCreated {len(collection.tasks)} sample tasks")
        
        # Export sample tasks
        exporter = TaskExporter()
        exporter.to_json(collection, "sample_tasks.json")
        exporter.to_markdown(collection, "sample_tasks.md")
        
        print("✓ Exported sample tasks to sample_tasks.json and sample_tasks.md")


if __name__ == "__main__":
    main()
