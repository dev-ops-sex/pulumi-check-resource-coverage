# pulumi-check-resource-coverage

A Turborepo-powered monorepo for checking and visualizing Pulumi resource coverage across cloud providers.

## 🏗️ Monorepo Structure

This repository uses [Turborepo](https://turbo.build) for efficient task orchestration and caching.

```
workspace/
├── apps/
│   └── web/              # Web application for coverage visualization
├── packages/
│   ├── core/             # Core utilities for coverage checking
│   └── ui/               # Shared UI components
├── turbo.json            # Turborepo pipeline configuration
└── pnpm-workspace.yaml   # pnpm workspace definition
```

## 🚀 Quick Start

### Prerequisites

- Node.js >= 18.0.0
- pnpm >= 8.0.0

### Installation

```bash
# Install dependencies
pnpm install

# Build all packages
pnpm build

# Run tests
pnpm test

# Start development servers
pnpm dev
```

## 📦 Packages

### `@pulumi-coverage/core`
Core utilities for Pulumi resource coverage analysis:
- Resource coverage calculation
- Provider comparison
- Coverage report generation

### `@pulumi-coverage/ui`
Reusable UI components for coverage visualization:
- Coverage display components
- Status indicators
- Report formatters

### `@pulumi-coverage/web`
Web application for interactive coverage exploration:
- Multi-provider comparison
- Real-time coverage tracking
- Historical analysis

## 🔧 Available Commands

```bash
pnpm build          # Build all packages
pnpm type-check     # Type check all packages
pnpm lint           # Lint all packages
pnpm test           # Run all tests
pnpm dev            # Start dev servers
pnpm clean          # Clean build artifacts
```

## ⚡ Turborepo Features

This monorepo leverages Turborepo for:

- **Fast Builds**: Caching eliminates redundant work (75x faster on cache hit!)
- **Smart Task Orchestration**: Automatic dependency-based task ordering
- **Parallel Execution**: Run independent tasks simultaneously
- **Incremental Builds**: Only rebuild what changed

### Performance Example

```bash
# First run (cold cache)
pnpm turbo run build --summarize
# Time: ~2.4s

# Second run (warm cache)
pnpm turbo run build --summarize
# Time: ~32ms >>> FULL TURBO (75x faster!)
```

## 📚 Documentation

- [Turborepo Setup Guide](./TURBOREPO_SETUP.md) - Complete guide to the pipeline configuration and caching
- [Task Dependencies](./TURBOREPO_SETUP.md#-task-dependency-graph) - How tasks are orchestrated
- [Cache Behavior](./TURBOREPO_SETUP.md#-cache-behavior) - Understanding cache invalidation

## 🎯 Pipeline Tasks

The monorepo includes these configured tasks:

| Task | Description | Cached | Depends On |
|------|-------------|--------|------------|
| `build` | Compile TypeScript | ✅ | `^build`, `type-check` |
| `type-check` | Validate types | ✅ | `^build` |
| `lint` | Lint source files | ✅ | - |
| `test` | Run test suites | ✅ | `build` |
| `deploy` | Deploy to cloud | ❌ | `build`, `test` |
| `dev` | Development server | ❌ | - |

## 🔍 Advanced Usage

### Run tasks for specific packages

```bash
pnpm turbo run build --filter=@pulumi-coverage/core
```

### Visualize dependency graph

```bash
pnpm turbo run build --graph
```

### Force rebuild without cache

```bash
pnpm turbo run build --force
```

### Dry run to see execution plan

```bash
pnpm turbo run build --dry
```

## 🏷️ Labels

- `setup` - Initial project configuration
- `turborepo` - Turborepo-related tasks
- `high-priority` - Critical for project success
- `performance` - Performance optimization

## 📊 Project Status

**Priority:** 🔴 High  
**Effort:** 3 points  
**Status:** ✅ Complete

## 🔗 Resources

- [Turborepo Documentation](https://turbo.build/repo/docs)
- [pnpm Workspaces](https://pnpm.io/workspaces)
- [Pulumi Documentation](https://www.pulumi.com/docs/)

## 📄 License

Private repository - all rights reserved.
