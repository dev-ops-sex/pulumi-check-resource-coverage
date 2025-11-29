# pulumi-check-resource-coverage

A monorepo for Pulumi resource coverage checking, configured with TypeScript Project References for efficient compilation.

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Build all packages
npm run build

# Run the application
node projects/app/dist/index.js
```

## 📦 Packages

- **`components/s3-bucket`** - S3 bucket component library
- **`infrastructure/core`** - Core infrastructure utilities
- **`projects/app`** - Main application

## 🔧 TypeScript Setup

This monorepo uses TypeScript Project References for:
- ⚡ Fast incremental compilation
- 🔗 Cross-package type checking
- 📝 Automatic declaration file generation
- 🎯 Smart dependency tracking

See [TYPESCRIPT_SETUP.md](./TYPESCRIPT_SETUP.md) for detailed documentation.

## 📜 Scripts

- `npm run build` - Build all packages
- `npm run build:clean` - Clean all build outputs
- `npm run build:force` - Force rebuild all packages
- `npm run build:watch` - Watch mode for development
- `npm run clean` - Remove all dist directories