.PHONY: help install test test-unit test-integration lint validate deploy clean

# Default target
.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "DABs Testing & Deployment Commands"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements-dev.txt

install-prod: ## Install production dependencies only
	pip install databricks-sdk databricks-connect

test: ## Run all tests
	pytest tests/ -v

test-unit: ## Run unit tests only
	pytest tests/unit/ -v

test-integration: ## Run integration tests (requires deployed bundle)
	pytest tests/integration/ -v -m "not slow"

test-all: ## Run all tests including slow ones
	pytest tests/ -v --run-slow

test-coverage: ## Run tests with coverage report
	pytest tests/ --cov=src --cov-report=html --cov-report=term-missing

lint: ## Run linting and formatting checks
	ruff check .
	mypy src/ --ignore-missing-imports

format: ## Format code
	ruff format .

validate: ## Validate bundle configuration
	databricks bundle validate --strict --target dev

validate-all: ## Validate all targets
	databricks bundle validate --strict --target dev
	databricks bundle validate --strict --target uat
	databricks bundle validate --strict --target prod

deploy-dev: validate ## Deploy to dev environment
	databricks bundle deploy --target dev

deploy-uat: validate ## Deploy to UAT environment
	databricks bundle deploy --target uat

deploy-prod: validate ## Deploy to production (requires confirmation)
	@echo "⚠️  WARNING: Deploying to PRODUCTION"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		databricks bundle deploy --target prod; \
	else \
		echo "Deployment cancelled"; \
	fi

run-job: ## Run a specific job (usage: make run-job JOB=job_name)
	@if [ -z "$(JOB)" ]; then \
		echo "Error: JOB parameter required. Usage: make run-job JOB=job_name"; \
		exit 1; \
	fi
	databricks bundle run $(JOB) --target dev

clean: ## Clean up temporary files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

ci-test: ## Run CI test pipeline locally
	@echo "Running unit tests..."
	pytest tests/unit/ -v
	@echo "Validating bundle..."
	databricks bundle validate --strict --target dev
	@echo "✅ CI tests passed"

setup: install ## Setup development environment
	@echo "Setting up development environment..."
	@echo "✅ Setup complete"
