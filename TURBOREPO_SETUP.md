# Turborepo Pipeline Configuration

This document explains the Turborepo pipeline configuration, caching behavior, and usage guide for this monorepo.

## 📁 Monorepo Structure

```
workspace/
├── apps/
│   └── web/                    # Web application
├── packages/
│   ├── core/                   # Core utilities
│   └── ui/                     # UI components
├── turbo.json                  # Turborepo configuration
├── package.json                # Root package.json
└── pnpm-workspace.yaml         # pnpm workspace configuration
```

## 🔧 Pipeline Configuration

The pipeline is defined in `turbo.json` and configures how tasks are executed across the monorepo.

### Task Definitions

#### `build`
Compiles TypeScript and generates production artifacts.

```json
{
  "dependsOn": ["^build", "type-check"],
  "outputs": ["dist/**", ".next/**", "build/**"],
  "cache": true
}
```

- **`^build`**: Builds all workspace dependencies first (e.g., `core` before `ui`)
- **`type-check`**: Runs type checking before building the current package
- **`outputs`**: Specifies which directories to cache
- **`cache: true`**: Enables caching for this task

#### `type-check`
Validates TypeScript types without generating output.

```json
{
  "dependsOn": ["^build"],
  "outputs": [],
  "cache": true
}
```

- Depends on dependencies being built first (for type resolution)
- No output files, but logs are cached

#### `lint`
Runs linting on source files.

```json
{
  "outputs": [],
  "cache": true
}
```

- No dependencies, can run in parallel
- Results are cached

#### `test`
Executes test suites.

```json
{
  "dependsOn": ["build"],
  "outputs": ["coverage/**"],
  "cache": true
}
```

- Requires build to complete first
- Caches test coverage reports

#### `deploy`
Deploys the application (typically to cloud providers).

```json
{
  "dependsOn": ["build", "test"],
  "cache": false,
  "persistent": true
}
```

- **`cache: false`**: Never cached (deployment is non-deterministic)
- **`persistent: true`**: Long-running task that doesn't exit immediately

#### `dev`
Starts development server.

```json
{
  "cache": false,
  "persistent": true
}
```

- Not cached (interactive and non-deterministic)
- Long-running process

## 🚀 Usage

### Running Tasks

```bash
# Build all packages
pnpm turbo run build

# Run multiple tasks in parallel
pnpm turbo run build test lint

# Build with performance summary
pnpm turbo run build --summarize

# View dependency graph
pnpm turbo run build --graph

# Dry run (show what would execute)
pnpm turbo run build --dry

# Force re-run without cache
pnpm turbo run build --force

# Run task in specific package
pnpm turbo run build --filter=@pulumi-coverage/core
```

### Available Scripts

From the root `package.json`:

```bash
pnpm build        # Build all packages
pnpm type-check   # Type check all packages
pnpm lint         # Lint all packages
pnpm test         # Test all packages
pnpm dev          # Start dev servers
pnpm clean        # Clean all build artifacts
```

## 💾 Cache Behavior

### How Caching Works

1. **Input Hashing**: Turbo creates a hash from:
   - Source files in the package
   - `package.json` dependencies
   - Global dependencies (e.g., `.env` files)
   - Task configuration

2. **Cache Lookup**: Before running a task, Turbo checks if the hash matches a cached result

3. **Cache Hit**: If found, outputs are restored and logs are replayed (near-instant)

4. **Cache Miss**: Task executes normally and results are cached

### Cache Invalidation Scenarios

The cache is automatically invalidated when:

1. **Source Files Change**
   ```bash
   # Editing any .ts file will invalidate cache for that package
   vim packages/core/src/index.ts
   ```

2. **Dependencies Change**
   ```bash
   # Updating dependencies invalidates cache
   pnpm add lodash
   ```

3. **Task Configuration Changes**
   ```bash
   # Modifying turbo.json invalidates related tasks
   vim turbo.json
   ```

4. **Global Dependencies Change**
   ```bash
   # Changing .env invalidates all tasks (due to globalDependencies)
   echo "NEW_VAR=value" >> .env
   ```

5. **Transitive Dependencies Change**
   ```bash
   # If core changes, ui and web caches are invalidated (due to ^build)
   vim packages/core/src/index.ts
   ```

### Cache Locations

- **Local Cache**: `.turbo/cache/` (gitignored)
- **Remote Cache**: Not configured (can be enabled with Vercel/custom providers)

### Performance Example

First run (cold cache):
```
Tasks:    6 successful, 6 total
Cached:    0 cached, 6 total
Time:    2.396s
```

Second run (warm cache):
```
Tasks:    6 successful, 6 total
Cached:    6 cached, 6 total
Time:    32ms >>> FULL TURBO
```

**~75x faster!** 🚀

## 📊 Task Dependency Graph

The pipeline ensures tasks run in the correct order:

```
@pulumi-coverage/core
├── type-check
└── build (depends on type-check)

@pulumi-coverage/ui
├── type-check (depends on core#build)
└── build (depends on core#build, ui#type-check)

@pulumi-coverage/web
├── type-check (depends on core#build, ui#build)
└── build (depends on core#build, ui#build, web#type-check)

@pulumi-coverage/web
└── test (depends on web#build)
```

### Visualization

Generate a visual graph:

```bash
pnpm turbo run build --graph
```

This outputs a Graphviz DOT format showing all task dependencies.

## 🔑 Key Concepts

### `^build` Pattern

The `^` prefix means "build dependencies first":

```json
{
  "build": {
    "dependsOn": ["^build"]
  }
}
```

This ensures:
- `core` builds before `ui` and `web`
- `ui` builds before `web`
- Parallel execution where possible

### Parallel Execution

Tasks without dependencies run in parallel:

```bash
# These run simultaneously:
# - core:type-check
# - ui:lint
# - web:lint
pnpm turbo run type-check lint
```

### Task Outputs

Specify which files to cache:

```json
{
  "outputs": [
    "dist/**",      // Compiled JS
    ".next/**",     // Next.js build
    "build/**",     // Custom build output
    "coverage/**"   // Test coverage
  ]
}
```

Globs are relative to each package directory.

## 🧪 Testing the Pipeline

### Verify Task Order

```bash
pnpm turbo run build --dry=json | jq '.tasks[].taskId'
```

Expected order:
1. `@pulumi-coverage/core#type-check`
2. `@pulumi-coverage/core#build`
3. `@pulumi-coverage/ui#type-check`
4. `@pulumi-coverage/ui#build`
5. `@pulumi-coverage/web#type-check`
6. `@pulumi-coverage/web#build`

### Verify Caching

```bash
# First run
pnpm turbo run build --summarize
# Check: "Cached: 0 cached"

# Second run (no changes)
pnpm turbo run build --summarize
# Check: "Cached: 6 cached" and ">>> FULL TURBO"
```

### Test Cache Invalidation

```bash
# Build with cache
pnpm turbo run build

# Modify a file
echo "// comment" >> packages/core/src/index.ts

# Build again
pnpm turbo run build
# Check: Only core, ui, and web are rebuilt (cache invalidated)
```

## 🎯 Best Practices

1. **Keep Tasks Deterministic**: Cached tasks should always produce the same output for the same input

2. **Specify All Outputs**: Include all generated files in `outputs` array

3. **Use `^build` for Dependencies**: Ensure workspace dependencies build first

4. **Don't Cache Non-Deterministic Tasks**: Use `cache: false` for deploy, dev, etc.

5. **Global Dependencies**: Add files that affect all packages to `globalDependencies`:
   ```json
   {
     "globalDependencies": [".env", ".nvmrc", "tsconfig.base.json"]
   }
   ```

6. **Remote Caching**: Enable for CI/CD to share cache across machines:
   ```bash
   pnpm turbo run build --remote-only
   ```

## 🔗 Resources

- [Turborepo Documentation](https://turbo.build/repo/docs)
- [Pipeline Configuration](https://turbo.build/repo/docs/core-concepts/monorepos/running-tasks)
- [Caching Guide](https://turbo.build/repo/docs/core-concepts/caching)
- [Remote Caching](https://turbo.build/repo/docs/core-concepts/remote-caching)

## 🆘 Troubleshooting

### Cache Not Working

```bash
# Clear local cache
rm -rf .turbo/cache

# Force rebuild
pnpm turbo run build --force
```

### Tasks Running Out of Order

Check `turbo.json` for correct `dependsOn` configuration:

```bash
pnpm turbo run build --dry
```

### Slow Builds

```bash
# Analyze with summary
pnpm turbo run build --summarize

# Check summary report
cat .turbo/runs/*.json | jq
```

## ✅ Acceptance Criteria Checklist

- ✅ `turbo run build` executes tasks in correct order
- ✅ Caching works (2nd run is instant with FULL TURBO)
- ✅ Parallel execution works where possible
- ✅ `turbo run build --graph` shows dependency graph
- ✅ Documentation includes cache behavior explanation
- ✅ `turbo.json` configured with all required tasks
- ✅ Task dependencies configured with `dependsOn`
- ✅ Output caching configured with `outputs` arrays
- ✅ Local caching enabled by default
- ✅ Cache inputs automatically detected (source files, dependencies)
