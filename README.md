# Task Extraction from Browser Snapshots

This project extracts structured task information from browser snapshot files, including titles, descriptions, priorities, effort points, dependencies, and implementation details. It's designed for importing GCP tasks from Perplexity into Task Master.

## Features

- **Flexible Input**: Supports both HTML and JSON snapshot formats
- **Comprehensive Extraction**: Extracts titles, descriptions, priorities, effort points, dependencies, implementation details, status, and tags
- **Multiple Export Formats**: Export to JSON, CSV, or Markdown
- **Smart Parsing**: Uses pattern matching and heuristics to extract structured data from unstructured sources
- **Extensible**: Easy to add new parsing strategies and export formats

## Installation

1. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Quick Start

```python
from snapshot_parser import extract_tasks
from export_tasks import TaskExporter

# Extract tasks from a snapshot file
tasks = extract_tasks("browser_snapshot.html")

# Display tasks
for task in tasks.tasks:
    print(f"Title: {task.title}")
    print(f"Priority: {task.priority.value}")
    print(f"Status: {task.status.value}")
    print(f"Effort: {task.effort_points} points")
    print()

# Export to different formats
exporter = TaskExporter()
exporter.to_json(tasks, "tasks.json")
exporter.to_csv(tasks, "tasks.csv")
exporter.to_markdown(tasks, "tasks.md")
```

### Creating Tasks Programmatically

```python
from task_structure import Task, TaskCollection, Priority, TaskStatus
from datetime import datetime

# Create a task
task = Task(
    title="Setup GCP Infrastructure",
    description="Configure GCP project with necessary APIs and permissions",
    priority=Priority.HIGH,
    effort_points=5,
    dependencies=["Project approval"],
    implementation_details="1. Create project\n2. Enable APIs",
    status=TaskStatus.TODO,
    tags=["gcp", "infrastructure"],
    created_at=datetime.now()
)

# Add to collection
collection = TaskCollection()
collection.add_task(task)
```

### Running the Example

```bash
python example_usage.py
```

## Task Structure

Each task contains the following fields:

- **title**: Task title/name (required)
- **description**: Detailed task description
- **priority**: Task priority (LOW, MEDIUM, HIGH, CRITICAL)
- **effort_points**: Story points or effort estimation (integer)
- **dependencies**: List of task IDs or names this task depends on
- **implementation_details**: Technical implementation notes
- **status**: Current task status (TODO, IN_PROGRESS, BLOCKED, DONE)
- **tags**: Additional tags/labels for categorization
- **created_at**: Task creation timestamp
- **metadata**: Additional metadata from the source

## Snapshot Format

### HTML Snapshots

The parser can extract tasks from HTML files with various structures:

1. **Task Containers**: Elements with class names like `task`, `item`, or `todo`
2. **Structured Sections**: Article elements or sections with headings
3. **Full Document**: Extracts single task from entire page content

### JSON Snapshots

JSON files should contain task data in one of these formats:

```json
{
  "tasks": [
    {
      "title": "Task Title",
      "description": "Task description",
      "priority": "high",
      "effort_points": 5,
      "dependencies": ["task-1", "task-2"],
      "implementation_details": "Implementation notes",
      "status": "todo",
      "tags": ["tag1", "tag2"]
    }
  ]
}
```

Or as a simple array:

```json
[
  {
    "title": "Task 1",
    "description": "Description"
  },
  {
    "title": "Task 2",
    "description": "Description"
  }
]
```

## Export Formats

### JSON Export

Structured JSON format with all task fields:

```bash
python -c "from snapshot_parser import extract_tasks; from export_tasks import TaskExporter; TaskExporter.to_json(extract_tasks('snapshot.html'), 'output.json')"
```

### CSV Export

Flat CSV format suitable for spreadsheets:

```bash
python -c "from snapshot_parser import extract_tasks; from export_tasks import TaskExporter; TaskExporter.to_csv(extract_tasks('snapshot.html'), 'output.csv')"
```

### Markdown Export

Human-readable markdown format:

```bash
python -c "from snapshot_parser import extract_tasks; from export_tasks import TaskExporter; TaskExporter.to_markdown(extract_tasks('snapshot.html'), 'output.md')"
```

## Advanced Usage

### Filtering Tasks

```python
from task_structure import Priority, TaskStatus

tasks = extract_tasks("snapshot.html")

# Get high priority tasks
high_priority = tasks.get_by_priority(Priority.HIGH)

# Get tasks in progress
in_progress = tasks.get_by_status(TaskStatus.IN_PROGRESS)
```

### Custom Parsing

You can extend the `SnapshotParser` class to add custom parsing logic:

```python
from snapshot_parser import SnapshotParser

class CustomParser(SnapshotParser):
    def _extract_task_from_dict(self, data):
        # Custom extraction logic
        task = super()._extract_task_from_dict(data)
        # Add custom processing
        return task
```

## Project Structure

```
.
├── task_structure.py      # Task data models
├── snapshot_parser.py     # Parser for extracting tasks
├── export_tasks.py        # Export functionality
├── example_usage.py       # Usage examples
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Integration with Task Master

This tool is designed as the first step in importing GCP tasks from Perplexity into Task Master:

1. **Extract**: Use this tool to extract structured task data from browser snapshots
2. **Transform**: Convert tasks to Task Master's format (if needed)
3. **Import**: Import tasks into Task Master

## Contributing

To add support for new snapshot formats or improve extraction:

1. Extend the pattern matching in `SnapshotParser`
2. Add new extraction methods
3. Update the `parse_html()` or `parse_json()` methods

## License

[Add your license here]
