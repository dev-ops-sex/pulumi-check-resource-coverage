# TypeScript Project References Setup

This monorepo uses TypeScript Project References for efficient compilation and type checking across workspaces.

## 📁 Structure

```
/workspace
├── tsconfig.json              # Root config with project references
├── tsconfig.base.json         # Shared TypeScript settings
├── components/
│   └── s3-bucket/             # Component package (no dependencies)
│       ├── src/
│       ├── dist/
│       ├── package.json
│       └── tsconfig.json
├── infrastructure/
│   └── core/                  # Infrastructure package (depends on s3-bucket)
│       ├── src/
│       ├── dist/
│       ├── package.json
│       └── tsconfig.json
└── projects/
    └── app/                   # Application (depends on s3-bucket and core)
        ├── src/
        ├── dist/
        ├── package.json
        └── tsconfig.json
```

## 🔧 Configuration Files

### Root `tsconfig.json`

Contains references to all workspace projects. No files are included directly in the root config.

```json
{
  "files": [],
  "references": [
    { "path": "./components/s3-bucket" },
    { "path": "./infrastructure/core" },
    { "path": "./projects/app" }
  ]
}
```

### `tsconfig.base.json`

Shared TypeScript compiler options extended by all workspace configs:

- **Target**: ES2020
- **Module**: CommonJS
- **Strict Mode**: Enabled
- **Declaration Files**: Enabled with source maps
- **Incremental Builds**: Enabled

### Workspace `tsconfig.json`

Each workspace extends the base config and adds:

- `composite: true` - Enables project references
- `outDir: ./dist` - Output directory
- `rootDir: ./src` - Source directory
- `references: []` - Dependencies on other workspaces

## 📦 Dependencies

```
s3-bucket (no dependencies)
    ↓
infrastructure/core (depends on s3-bucket)
    ↓
projects/app (depends on s3-bucket and infrastructure/core)
```

## 🏗️ Build Commands

### Full Build

```bash
npm run build
# or
tsc --build
```

Builds all projects in dependency order. Only rebuilds projects that have changed.

### Clean Build

```bash
npm run build:clean
# or
tsc --build --clean
```

Removes all compiled output files.

### Force Rebuild

```bash
npm run build:force
# or
tsc --build --force
```

Forces rebuild of all projects regardless of whether they've changed.

### Watch Mode

```bash
npm run build:watch
# or
tsc --build --watch
```

Watches for file changes and automatically rebuilds affected projects.

### Verbose Build

```bash
tsc --build --verbose
```

Shows detailed build information including which projects are being built and why.

## ⚡ Incremental Compilation

TypeScript Project References enable intelligent incremental compilation:

1. **First Build**: Compiles all projects and creates `.tsbuildinfo` files
2. **Subsequent Builds**: Only recompiles changed projects and their dependents
3. **Fast Rebuilds**: Build times are significantly reduced after the initial compilation

### Example Build Output

```bash
$ tsc --build --verbose

Projects in this build: 
    * components/s3-bucket/tsconfig.json
    * infrastructure/core/tsconfig.json
    * projects/app/tsconfig.json
    * tsconfig.json

Project 'components/s3-bucket/tsconfig.json' is up to date
Project 'infrastructure/core/tsconfig.json' is up to date
Project 'projects/app/tsconfig.json' is up to date
```

## 📝 Generated Files

Each workspace generates:

- **`.js` files**: Compiled JavaScript output
- **`.js.map` files**: Source maps for debugging
- **`.d.ts` files**: TypeScript declaration files
- **`.d.ts.map` files**: Declaration source maps
- **`.tsbuildinfo` files**: Incremental build cache

## ✅ Verification

### Check Build Success

```bash
$ tsc --build
$ echo $?
0  # Success
```

### Verify Incremental Builds

```bash
# First build
$ time tsc --build
real    0m0.623s

# No changes - should be instant
$ time tsc --build
real    0m0.235s
```

### Test Generated Code

```bash
$ node projects/app/dist/index.js
Pulumi Resource Coverage Checker
=================================

Project: pulumi-coverage
Environment: production

Configured buckets:
  - data-bucket: pulumi-coverage-data (us-east-1)
  - logs-bucket: pulumi-coverage-logs (us-east-1)
```

## 🎯 Benefits

1. **Fast Builds**: Only changed projects are rebuilt
2. **Type Safety**: Cross-package imports are fully typed
3. **Declaration Files**: Automatic generation of `.d.ts` files
4. **Editor Support**: Excellent IDE integration and IntelliSense
5. **Dependency Tracking**: TypeScript understands project dependencies

## 📊 Performance

- **Full Rebuild**: ~0.6s (all projects)
- **Incremental Build**: ~0.2s (no changes)
- **Single Project Change**: ~0.3-0.4s (changed project + dependents)

All build times are well under the 5-second requirement. ✅

## 🔗 References

- [TypeScript Project References](https://www.typescriptlang.org/docs/handbook/project-references.html)
- [TypeScript Composite Projects](https://www.typescriptlang.org/docs/handbook/project-references.html#composite)
- [Turborepo TypeScript](https://turbo.build/repo/docs/handbook/linting/typescript)
