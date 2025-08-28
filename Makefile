# Makefile for code-assistant project
# Uses uv for dependency management and task running

.PHONY: help help-all install install-dev setup-gh-token run run-cmd health oauth-jira oauth-github oauth-github-device oauth-verify-jira oauth-verify-jira-tools fmt lint type pyright test test-integration test-jira check validate

# Default target
help:  ## Show this help message
	@echo "🤖 Code Assistant - Available Commands"
	@echo ""
	@echo "📦 Setup & Installation:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -E "(install|setup)" | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "🏃 Running the Agent:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -E "(run|oauth-check)" | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "🔐 Authentication:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -E "(oauth|setup-gh)" | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "🧪 Development & Quality:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -E "(fmt|lint|type|test|check|validate)" | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "For more commands: make help-all"

help-all:  ## Show all available commands
	@echo "🤖 Code Assistant - All Available Commands"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# =============================================================================
# 📦 Setup & Installation
# =============================================================================

setup:  ## Interactive environment setup
	./scripts/setup_env.sh

install:  ## Install project dependencies
	uv sync --no-dev

install-dev:  ## Install with development dependencies
	uv sync

setup-gh-token:  ## Setup GitHub token from GitHub CLI
	uv run --active python scripts/setup_gh_token.py

setup-jira-token:  ## Setup Jira token from Jira CLI
	uv run --active python scripts/setup_jira_token.py

# =============================================================================
# 🔐 Authentication Helpers
# =============================================================================

# Reusable authentication function that exports AWS credentials for use in subsequent commands
# Usage: $(call AWS_AUTH_WITH_EXPORT,your_command_here)
# Best for: Commands that need AWS environment variables exported to their process
define AWS_AUTH_WITH_EXPORT
	@echo "🔐 Authenticating to AWS SSO..."
	@aws sso login --profile freedom || (echo "❌ AWS SSO login failed" && exit 1)
	@export $$(aws configure export-credentials --profile freedom --format env); \
	if [ -n "$$AWS_ACCESS_KEY_ID" ]; then \
		echo "✅ AWS SSO authentication successful"; \
		$(1); \
	else \
		echo "❌ AWS SSO authentication failed"; \
		exit 1; \
	fi
endef

# Simple authentication function for commands that handle their own environment
# Usage: $(call AWS_AUTH_SIMPLE)
# Best for: Commands that run in the same shell session and inherit environment
define AWS_AUTH_SIMPLE
	@echo "🔐 Authenticating to AWS SSO..."
	@aws sso login --profile freedom && echo "✅ AWS SSO authentication successful" || (echo "❌ AWS SSO authentication failed" && exit 1)
endef

# =============================================================================
# 🏃 Running the Agent  
# =============================================================================

run:  ## Run the agent (interactive mode)
	$(call AWS_AUTH_WITH_EXPORT,echo "🚀 Starting Code Assistant..." && uv run --active python scripts/run_agent.py --interactive)

run-cmd:  ## Run single command (usage: make run-cmd your command here)
	@if [ -z "$(filter-out $@,$(MAKECMDGOALS))" ]; then \
		echo "Usage: make run-cmd your command here"; \
		echo "Example: make run-cmd List all Python files in src directory"; \
		exit 1; \
	fi
	$(call AWS_AUTH_WITH_EXPORT,echo "🚀 Running command: $(filter-out $@,$(MAKECMDGOALS))" && uv run --active python scripts/run_agent.py --prompt "$(filter-out $@,$(MAKECMDGOALS))")

# This prevents make from treating the command arguments as targets
%:
	@:

health:  ## Run health check
	$(call AWS_AUTH_WITH_EXPORT,uv run --active python scripts/run_agent.py --health-check)

# =============================================================================
# 🔐 Authentication
# =============================================================================

aws-sso-setup:  ## Setup AWS SSO profile for freedom
	@echo "🔐 Setting up AWS SSO profile..."
	@./scripts/setup_aws_sso.sh

aws-sso-login:  ## Login to AWS SSO
	@echo "🔐 Logging into AWS SSO..."
	@aws sso login --profile freedom && echo "✅ AWS SSO login successful" || (echo "❌ AWS SSO login failed" && exit 1)

oauth-jira:  ## Jira OAuth flow initialization
	uv run --active python scripts/testing/run_jira_oauth.py --user-id cli

oauth-github:  ## GitHub OAuth browser flow
	uv run --active python scripts/testing/run_git_oauth.py --mode redirect --user-id cli

oauth-github-device:  ## GitHub OAuth device flow (headless)
	uv run --active python scripts/testing/run_git_oauth.py --mode device --user-id cli

# =============================================================================
# 🧪 Development & Quality
# =============================================================================

fmt:  ## Format code with ruff
	uv run --active ruff format .
	uv run --active ruff check --fix .

lint:  ## Lint code with ruff
	uv run --active ruff check .

type: pyright  ## Run type checking with Pyright (aligns with Pylance)

pyright:  ## Type check with Pyright (aligns with Pylance)
	uv run --active pyright

test:  ## Run tests with pytest
	uv run --active pytest

test-cov:  ## Run tests with coverage
	uv run --active pytest --cov=src --cov-report=term-missing --cov-report=html

test-integration:  ## Run integration tests
	uv run --active pytest tests/test_integration.py -v

test-jira:  ## Run Jira integration tests  
	uv run --active pytest tests/test_jira_integration.py -v

check:  ## Run all quality checks (lint + type + validate + test)
	$(MAKE) lint
	$(MAKE) type
	$(MAKE) validate-fast
	$(MAKE) test

validate:  ## Comprehensive validation (imports + agent + environment)
	uv run --active python scripts/validate.py

# =============================================================================
# 🎮 Playground & Testing
# =============================================================================

playground-info:  ## Show playground information
	@echo "🎮 Playground Information:"
	@echo "   Directory: $(shell pwd)/playground"
	@echo "   Status: $(shell [ -d playground ] && echo "Ready" || echo "Not initialized")"
	@echo ""
	@echo "Available playground commands:"
	@echo "   make playground-clean    # Clean up old sessions"
	@echo "   make playground-reset    # Remove all sessions"
	@echo ""

playground-clean:  ## Clean up old playground sessions
	@echo "🧹 Cleaning up old playground sessions..."
	@find playground -type d -name "session_*" -mtime +1 -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Cleanup complete"

playground-reset:  ## Remove all playground sessions
	@echo "🗑️  Removing all playground sessions..."
	@rm -rf playground/session_* 2>/dev/null || true
	@echo "✅ All sessions removed"

# =============================================================================
# 🐳 Docker & Deployment
# =============================================================================

# Docker functionality moved to feature/docker-support branch
# Use: git checkout feature/docker-support
# Then: make docker-build && make docker-run

# =============================================================================
# 🔧 Advanced Commands (Hidden from main help)
# =============================================================================

# Quality & Testing (Advanced)
lint-fix: fmt  # Hidden: Alias for fmt
type-strict:  # Hidden: Strict type checking
	uv run mypy . --strict

test-unit:  # Hidden: Run only unit tests
	uv run pytest -m "unit"


test-fast:  # Hidden: Run tests without slow markers
	uv run pytest -m "not slow"

cov:  # Hidden: Run tests with coverage report
	uv run pytest --cov=src --cov-report=term-missing --cov-report=html

# Validation (Advanced)
validate-fast:  # Hidden: Fast validation (skips agent init)
	uv run python scripts/validate.py --fast

validate-imports:  # Hidden: Validate imports only
	uv run python scripts/validate.py --imports-only

validate-agent:  # Hidden: Validate agent only
	uv run python scripts/validate.py --agent-only

validate-env:  # Hidden: Validate environment only
	uv run python scripts/validate.py --env-only

# Running (Advanced)
run-json:  # Hidden: Run command with JSON output
	@if [ -z "$(CMD)" ]; then \
		echo "Usage: make run-json CMD=\"your command here\""; \
		exit 1; \
	fi
	$(call AWS_AUTH_WITH_EXPORT,uv run python scripts/run_agent.py --prompt "$(CMD)" --json)

run-validate:  # Hidden: Run configuration validation
	$(call AWS_AUTH_WITH_EXPORT,uv run python scripts/run_agent.py --validate)

run-interactive:  # Hidden: Explicit interactive mode
	$(call AWS_AUTH_WITH_EXPORT,rc=0; uv run python scripts/run_agent.py --interactive || rc=$$?; if [ $$rc -eq 130 ]; then exit 0; else exit $$rc; fi)

setup-gh-token-force:  # Hidden: Force overwrite GitHub token
	uv run python scripts/setup_gh_token.py --force

# Development (Advanced)
build:  # Hidden: Build the package
	uv build

clean:  # Hidden: Clean up build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf .ruff_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

all:  # Hidden: Format, lint, type check, and test
	$(MAKE) fmt
	$(MAKE) lint  
	$(MAKE) type
	$(MAKE) test

pre-commit:  # Hidden: Install and run pre-commit hooks
	uv run pre-commit install
	uv run pre-commit run --all-files

dev-setup:  # Hidden: Complete development setup
	$(MAKE) install-dev
	$(MAKE) pre-commit

quick-check:  # Hidden: Quick quality check (fast tests + validation)
	$(MAKE) fmt
	$(MAKE) lint
	$(MAKE) type
	$(MAKE) validate-fast
	$(MAKE) test-fast

ci:  # Hidden: Simulate CI pipeline
	$(MAKE) install-dev
	$(MAKE) check
	$(MAKE) validate
	$(MAKE) cov

# =============================================================================
# 🚀 Common Workflows
# =============================================================================

full-oauth-test:  # Hidden: Test complete OAuth workflow
	@echo "🔐 Testing complete OAuth workflow..."
	$(MAKE) oauth-github
	$(MAKE) oauth-jira  
	$(MAKE) oauth-verify-jira

full-quality-check:  # Hidden: Run comprehensive quality checks
	@echo "🧪 Running comprehensive quality checks..."
	$(MAKE) fmt
	$(MAKE) lint
	$(MAKE) type
	$(MAKE) test-cov
	$(MAKE) validate

quick-start:  # Hidden: Quick development setup and verification
	@echo "🚀 Quick start setup..."
	$(MAKE) install-dev
	$(MAKE) fmt
	$(MAKE) lint 
	$(MAKE) test
	@echo "✅ Ready for development!"