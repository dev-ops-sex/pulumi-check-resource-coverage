# Task Extraction System - Usage Guide

## Overview

This system extracts structured task information from browser snapshots (HTML or JSON format) and exports them to various formats. It's designed for importing GCP tasks from Perplexity into Task Master.

## Quick Start

### 1. Basic Usage

Extract tasks from a snapshot file:

```python
from snapshot_parser import extract_tasks

# Extract from HTML or JSON file
tasks = extract_tasks("your_snapshot.html")

# Display tasks
for task in tasks.tasks:
    print(f"Title: {task.title}")
    print(f"Priority: {task.priority.value}")
    print(f"Effort: {task.effort_points} points")
    print()
```

### 2. Export to Different Formats

```python
from export_tasks import TaskExporter

# Create exporter
exporter = TaskExporter()

# Export to JSON
exporter.to_json(tasks, "tasks.json")

# Export to CSV (for spreadsheets)
exporter.to_csv(tasks, "tasks.csv")

# Export to Markdown (human-readable)
exporter.to_markdown(tasks, "tasks.md")
```

### 3. Run the Examples

```bash
# Run the included example
python3 example_usage.py

# Run tests
python3 test_extraction.py
```

## Supported Snapshot Formats

### HTML Snapshots

The parser automatically detects and extracts tasks from:
- **Task containers**: Elements with classes like `task`, `item`, `todo`
- **Structured sections**: Articles, sections with headings
- **Full document**: Single task from entire page

Example HTML structure:

```html
<article class="task-item" data-priority="high">
    <h2>Task Title</h2>
    <p>Task description here</p>
    <p>Priority: High</p>
    <p>Effort: 5 points</p>
    <p>Dependencies: Setup, Configuration</p>
    <p>Status: In Progress</p>
    <pre>Implementation details...</pre>
</article>
```

### JSON Snapshots

JSON format with flexible structure:

```json
{
  "tasks": [
    {
      "title": "Task Title",
      "description": "Detailed description",
      "priority": "high",
      "effort_points": 5,
      "status": "in_progress",
      "dependencies": ["task-1", "task-2"],
      "implementation_details": "Technical notes",
      "tags": ["tag1", "tag2"]
    }
  ]
}
```

## Extracted Information

Each task contains:

| Field | Type | Description |
|-------|------|-------------|
| `title` | string | Task name (required) |
| `description` | string | Detailed description |
| `priority` | enum | LOW, MEDIUM, HIGH, CRITICAL |
| `effort_points` | integer | Story points/effort estimation |
| `dependencies` | list | Task IDs/names this depends on |
| `implementation_details` | string | Technical implementation notes |
| `status` | enum | TODO, IN_PROGRESS, BLOCKED, DONE |
| `tags` | list | Tags for categorization |
| `created_at` | datetime | Extraction timestamp |
| `metadata` | dict | Additional source metadata |

## Advanced Features

### Filtering Tasks

```python
from task_structure import Priority, TaskStatus

# Get high priority tasks
high_priority_tasks = tasks.get_by_priority(Priority.HIGH)

# Get tasks currently in progress
in_progress_tasks = tasks.get_by_status(TaskStatus.IN_PROGRESS)
```

### Creating Tasks Programmatically

```python
from task_structure import Task, TaskCollection, Priority, TaskStatus
from datetime import datetime

# Create a new task
task = Task(
    title="Setup Infrastructure",
    description="Configure GCP project",
    priority=Priority.HIGH,
    effort_points=5,
    dependencies=["Approval"],
    implementation_details="Step by step guide...",
    status=TaskStatus.TODO,
    tags=["infrastructure", "gcp"],
    created_at=datetime.now()
)

# Add to collection
collection = TaskCollection()
collection.add_task(task)
```

### Working with Task Data

```python
# Convert task to dictionary
task_dict = task.to_dict()

# Create task from dictionary
task = Task.from_dict(task_dict)

# Export entire collection
collection_dict = collection.to_dict()
```

## Pattern Recognition

The parser uses intelligent pattern recognition to extract information:

### Priority Detection
- Keywords: `critical`, `high`, `medium`, `low`
- Priority indicators: `P0`, `P1`, `P2`, `P3`

### Effort Points Extraction
- Patterns: `effort: 5`, `5 points`, `story points: 8`, `SP: 3`

### Status Recognition
- `todo`, `to do`, `in progress`, `in_progress`, `blocked`, `done`, `completed`

### Dependencies
- Patterns: `depends on:`, `dependencies:`, `requires:`, `blocked by:`

## Example Workflow

### Complete Extraction Workflow

```python
#!/usr/bin/env python3
from snapshot_parser import extract_tasks
from export_tasks import TaskExporter

# 1. Extract tasks from browser snapshot
print("Extracting tasks...")
tasks = extract_tasks("perplexity_snapshot.html")

# 2. Display summary
print(f"Extracted {len(tasks.tasks)} tasks")
print(f"Source: {tasks.source}")

# 3. Filter critical tasks
from task_structure import Priority
critical_tasks = tasks.get_by_priority(Priority.CRITICAL)
print(f"Found {len(critical_tasks)} critical tasks")

# 4. Export to multiple formats
exporter = TaskExporter()
exporter.to_json(tasks, "output/tasks.json")
exporter.to_csv(tasks, "output/tasks.csv")
exporter.to_markdown(tasks, "output/tasks.md")

print("Export complete!")
```

## Integration with Task Master

### Step 1: Extract from Perplexity
1. Save the Perplexity conversation/page as HTML
2. Run the extraction: `python3 -m snapshot_parser your_file.html`

### Step 2: Review Extracted Data
```bash
# Check the markdown output
cat tasks.md

# Or view JSON
python3 -m json.tool tasks.json
```

### Step 3: Import to Task Master
Use the exported JSON file with Task Master's import functionality.

## Troubleshooting

### Common Issues

**Issue**: Tasks not extracted from HTML
- **Solution**: Check HTML structure, ensure tasks are in containers with recognizable class names or data attributes

**Issue**: Effort points showing as None
- **Solution**: Ensure effort points are specified as integers or with clear patterns like "5 points" or "effort: 5"

**Issue**: Dependencies not detected
- **Solution**: Use clear dependency patterns like "Dependencies: task1, task2" or "Depends on: setup"

### Testing Your Snapshots

```python
# Quick test
from snapshot_parser import extract_tasks

tasks = extract_tasks("your_file.html")
print(f"Extracted {len(tasks.tasks)} tasks")

for task in tasks.tasks:
    print(f"- {task.title} ({task.priority.value})")
```

## Performance Tips

1. **Large HTML files**: The parser handles large files efficiently using BeautifulSoup
2. **Multiple files**: Process files in batch:

```python
import glob
from snapshot_parser import extract_tasks
from task_structure import TaskCollection

# Merge tasks from multiple files
all_tasks = TaskCollection()
for file in glob.glob("snapshots/*.html"):
    tasks = extract_tasks(file)
    for task in tasks.tasks:
        all_tasks.add_task(task)
```

## Sample Files

The repository includes sample files for testing:

- `sample_browser_snapshot.html` - Example HTML snapshot with 6 GCP tasks
- `sample_browser_snapshot.json` - Same tasks in JSON format
- `extracted_tasks_example.md` - Example output in Markdown format

Try them out:

```bash
python3 -c "from snapshot_parser import extract_tasks; print(extract_tasks('sample_browser_snapshot.json').to_dict())"
```

## Next Steps

1. **Customize Extraction**: Extend `SnapshotParser` class for specific needs
2. **Add Export Formats**: Extend `TaskExporter` for new output formats
3. **Integrate with CI/CD**: Automate extraction in your workflow
4. **Build UI**: Create web interface for drag-and-drop extraction

## Support

For issues or questions:
1. Check the test files for working examples
2. Review the README.md for detailed documentation
3. Examine the sample snapshots for format examples
