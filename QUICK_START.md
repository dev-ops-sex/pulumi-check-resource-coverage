# Quick Start: Setting Task Dependencies

## TL;DR

Run either:

```bash
./set_dependencies.py
```

or 

```bash
./set_task_dependencies.sh
```

## The Dependencies

| Task | Depends On | Why |
|------|------------|-----|
| Task 4 | Tasks 1, 2 | Requires completion of initial setup tasks |
| Task 5 | Tasks 2, 4 | Builds on Task 2 and requires Task 4 results |
| Task 6 | Tasks 4, 5 | Final integration task needing both predecessors |
| Task 7 | Tasks 3, 4 | Alternative path combining Tasks 3 and 4 |

## Commands (Copy & Paste)

```bash
# Set all dependencies
add_dependency --task 4 --depends-on 1
add_dependency --task 4 --depends-on 2
add_dependency --task 5 --depends-on 2
add_dependency --task 5 --depends-on 4
add_dependency --task 6 --depends-on 4
add_dependency --task 6 --depends-on 5
add_dependency --task 7 --depends-on 3
add_dependency --task 7 --depends-on 4
```

## Current Status

⚠️ **Awaiting MCP Server Configuration**

The `add_dependency` tool is not currently available. Once the MCP server is configured:

1. Verify tool availability: `list_mcp_resources`
2. Run: `./set_dependencies.py` or `./set_task_dependencies.sh`
3. Verify dependencies are set correctly

## More Information

- **Full documentation:** [TASK_DEPENDENCIES.md](./TASK_DEPENDENCIES.md)
- **Status report:** [ISSUE_STE-15_STATUS.md](./ISSUE_STE-15_STATUS.md)
- **JSON config:** [task_dependencies.json](./task_dependencies.json)
