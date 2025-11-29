# pulumi-check-resource-coverage

A project to check resource coverage in Pulumi providers.

## Task Dependencies

This project has defined task dependencies to ensure proper execution order. See [TASK_DEPENDENCIES.md](./TASK_DEPENDENCIES.md) for the complete dependency graph and details.

### Quick Overview

- Task 4 depends on: Task #1, Task #2
- Task 5 depends on: Task #2, Task #4
- Task 6 depends on: Task #4, Task #5
- Task 7 depends on: Task #3, Task #4

## Setup

To set up the task dependencies, ensure you have the MCP (Model Context Protocol) server configured with the `add_dependency` tool, then run:

```bash
./set_dependencies.py
```

Or:

```bash
./set_task_dependencies.sh
```

### Documentation

- 📋 [Quick Start Guide](./QUICK_START.md) - Fast reference for setting dependencies
- 📊 [Full Dependency Documentation](./TASK_DEPENDENCIES.md) - Complete details with visual graph
- 📄 [Status Report](./ISSUE_STE-15_STATUS.md) - Current implementation status