.PHONY: help install build clean preview-dev preview-staging preview-prod up-dev up-staging up-prod destroy-dev destroy-staging destroy-prod outputs-dev outputs-staging outputs-prod

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies
	npm install

build: ## Build TypeScript code
	npm run build

clean: ## Clean build artifacts
	npm run clean

preview-dev: ## Preview changes for dev environment
	pulumi preview --stack dev

preview-staging: ## Preview changes for staging environment
	pulumi preview --stack staging

preview-prod: ## Preview changes for prod environment
	pulumi preview --stack prod

up-dev: ## Deploy to dev environment
	pulumi up --stack dev

up-staging: ## Deploy to staging environment
	pulumi up --stack staging

up-prod: ## Deploy to prod environment
	pulumi up --stack prod

destroy-dev: ## Destroy dev environment
	pulumi destroy --stack dev

destroy-staging: ## Destroy staging environment
	pulumi destroy --stack staging

destroy-prod: ## Destroy prod environment
	pulumi destroy --stack prod

outputs-dev: ## Show dev environment outputs
	pulumi stack output --stack dev

outputs-staging: ## Show staging environment outputs
	pulumi stack output --stack staging

outputs-prod: ## Show prod environment outputs
	pulumi stack output --stack prod

refresh-dev: ## Refresh dev stack state
	pulumi refresh --stack dev

refresh-staging: ## Refresh staging stack state
	pulumi refresh --stack staging

refresh-prod: ## Refresh prod stack state
	pulumi refresh --stack prod

validate: ## Validate TypeScript code
	npm run build
	@echo "✅ TypeScript validation passed"

init-stacks: ## Initialize all stacks (first time setup)
	@echo "Creating stacks..."
	pulumi stack init dev || echo "dev stack already exists"
	pulumi stack init staging || echo "staging stack already exists"
	pulumi stack init prod || echo "prod stack already exists"
	@echo "✅ All stacks initialized"

setup-tags: ## Setup tags for all stacks
	@echo "Setting up tags..."
	pulumi stack select dev && \
		pulumi stack tag set environment dev && \
		pulumi stack tag set project core-infrastructure && \
		pulumi stack tag set team platform
	pulumi stack select staging && \
		pulumi stack tag set environment staging && \
		pulumi stack tag set project core-infrastructure && \
		pulumi stack tag set team platform
	pulumi stack select prod && \
		pulumi stack tag set environment prod && \
		pulumi stack tag set project core-infrastructure && \
		pulumi stack tag set team platform
	@echo "✅ All tags configured"

list-stacks: ## List all stacks
	pulumi stack ls

setup: install build init-stacks setup-tags ## Complete first-time setup
	@echo "✅ Setup complete! Run 'make preview-dev' to preview dev environment"
