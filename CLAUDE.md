# Code Assistant - Claude Instructions

## 🎯 Purpose and Scope

**Primary Intent**: Build a production-ready AI agent optimizing for **security, reliability, and maintainability**. Focus on secure file operations and GitHub integration via MCP.

**What Claude Should Do**:

- Prioritize security in all file operations (path validation, size limits)
- Use existing OAuth/token authentication patterns
- Follow established error handling and logging patterns
- Maintain test coverage >80% for new features

**What Claude Should NOT Do**:

- Never commit sensitive data (.env files, tokens, keys)
- Don't bypass security validations or path traversal protection
- Avoid modifying core authentication flows without thorough testing
- Don't create direct AWS Bedrock calls (use Strands SDK)

**Primary Use Cases**: Backend agent development, OAuth integration, MCP server connectivity, secure file operations

## 📂 Project Context

**System Overview**: Production AI agent with Strands SDK + AWS Bedrock (Claude models) + GitHub/Jira OAuth + MCP integration. Focuses on secure file ops and repository management.

**Architecture**: Agent core (`src/agent/`) → Tools (`file_tools.py`) → Auth layer (`src/auth/`) → MCP servers → External APIs (GitHub, Jira)

**Critical Modules**:

- `src/agent/code_agent.py`: Main Strands agent with MCP client integration
- `src/auth/`: OAuth 2.0 flows with PKCE (GitHub, Jira)
- `src/auth/token_resolver.py`: Token management and resolution
- `src/config/settings.py`: Environment validation and configuration

**Constraints**:

- **Security**: Input validation, path traversal protection, read-only mode by default
- **Performance**: File size limits (10MB), rate limiting, connection pooling
- **Reliability**: Comprehensive error handling, structured logging, health checks

## 🛠️ Tech Stack and Standards

**Languages & Framework**:

- Python 3.12+ with type hints
- Strands Agents SDK for AI agent framework
- AWS Bedrock for Claude model access

**Package Management**: `uv` (modern Python package manager)
**Tooling**: `ruff` (linting/formatting), `pytest` (testing), `pyright` (type checking)

**Code Style**:

- Use `ruff` for formatting and linting (configured in `pyproject.toml`)
- Type hints required for public APIs
- Error handling via `src/utils/error_handler.py` patterns
- Logging via `src/utils/logger.py` structured logging

**Dependencies**:

- **Allowed**: Strands SDK, AWS SDK, standard library, established OAuth libraries
- **Restricted**: Direct AI model APIs (use Strands), unvetted auth libraries
- **New Dependencies**: Add to `pyproject.toml` with justification in PR

## ⚙️ Commands and Workflows (Copy-Pasteable)

### Setup and Bootstrap

```bash
# Quick setup (recommended)
./scripts/setup_env.sh

# Manual setup
python -m venv venv && source venv/bin/activate
uv pip install -e .
cp .env.example .env  # Edit with your credentials
```

### Inner Loop (Development)

```bash
# Format and lint
uv run ruff format . && uv run ruff check .

# Type check
uv run pyright

# Test with coverage
uv run pytest --cov=src --cov-report=term-missing

# Run agent with automatic AWS authentication
make run
make run-cmd "your prompt here"
make run-health
```

### Build and Deploy

```bash
# Local Docker
docker-compose up github-mcp -d

# Health check
curl http://localhost:8000/health

# Production deploy
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## 🔐 Security and Environment

**Critical Security Practices** (ALWAYS FOLLOW):

- All secrets in `.env` (NEVER commit)
- Validate file paths (prevent `../` attacks)
- Use read-only mode by default (`GITHUB_READ_ONLY=1`)
- Sanitize all inputs via existing validation patterns

**Required Environment Variables**:

```bash
# AWS (from authenticate command or explicit)
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_DEFAULT_REGION=ap-southeast-2

# GitHub (PAT or OAuth token)
GITHUB_PAT=ghp_your_token
GITHUB_MCP_URL=http://localhost:8000/mcp/

# Agent
AGENT_MODEL=anthropic.claude-3-5-sonnet-20241022-v2:0
```

**Optional OAuth Variables** (enable OAuth authentication flows):

```bash
# GitHub OAuth App (enables OAuth flow alternative to PAT)
GITHUB_CLIENT_ID=your_github_app_client_id
GITHUB_CLIENT_SECRET=your_github_app_client_secret

# Atlassian OAuth App (enables Jira integration via OAuth)
ATLASSIAN_CLIENT_ID=your_atlassian_app_client_id
ATLASSIAN_CLIENT_SECRET=your_atlassian_app_client_secret
```

**Authentication Flow**: PAT → OAuth → GitHub CLI (`gh auth token`) → Fail

## 🔐 CLI Authentication Patterns

**Reusable Authentication System**: All agent commands now use standardized authentication patterns that automatically handle AWS credential setup.

### Available Authentication Helpers

**For Agent Commands** (exports AWS environment variables):

```makefile
# Use this pattern for commands that need AWS credentials in their process
$(call AWS_AUTH_WITH_EXPORT,your_command_here)

# Example:
my-agent-command:
	$(call AWS_AUTH_WITH_EXPORT,uv run python scripts/run_agent.py --my-option)
```

**For Simple Commands** (inherits shell environment):

```makefile
# Use this pattern for commands that run in the same shell session
$(call AWS_AUTH_SIMPLE)

# Example:
my-simple-command:
	$(call AWS_AUTH_SIMPLE)
	@my_command_that_inherits_environment
```

### Commands with Built-in Authentication

All these commands automatically handle AWS authentication:

```bash
# Interactive agent mode
make run

# Single command execution
make run-cmd "your prompt here"

# Health check
make run-health

# JSON output mode
make run-json CMD="your command"

# Configuration validation
make run-validate

# Explicit interactive mode
make run-interactive
```

### Adding Authentication to New Commands

When creating new Makefile targets that use the agent:

```makefile
# ✅ CORRECT - For agent commands
my-new-agent-cmd:  ## Description
	$(call AWS_AUTH_WITH_EXPORT,uv run python scripts/run_agent.py --new-option)

# ✅ CORRECT - For non-agent commands
my-new-utility:  ## Description
	$(call AWS_AUTH_SIMPLE)
	@echo "Commands that inherit environment can follow"
```

### Authentication Troubleshooting

```bash
# Manual AWS authentication test
aws sso login --profile wealth-dev-au
echo $AWS_ACCESS_KEY_ID  # Should show your access key

# Test authentication integration
make run-health  # Should show ✅ AWS credentials available

# Debug authentication issues
make run-cmd "test authentication"  # Will show detailed auth status
```

**Authentication Flow**: PAT → OAuth → GitHub CLI (`gh auth token`) → Fail

## 🧪 Testing Strategy

**Test Commands**:

```bash
# All tests with coverage
uv run pytest --cov=src --cov-report=html

# Unit tests only
uv run pytest tests/test_*.py -v

# Integration tests
uv run pytest tests/test_integration.py -v

# Watch mode (if available)
uv run pytest-watch
```

**Coverage Requirements**: >80% for new code, >90% for security-critical modules

**Test Structure**:

- **Unit**: Individual component testing
- **Integration**: MCP server and OAuth flow testing
- **Security**: Input validation and path traversal testing

## 🚨 Troubleshooting (Quick Fixes)

**Authentication Issues**:

```bash
# Check AWS credentials
aws sts get-caller-identity

# Get AWS credentials
aws sso login --profile wealth-dev-au

# GitHub token validation
curl -H "Authorization: Bearer $GITHUB_PAT" https://api.github.com/user

# OAuth flow test
python scripts/testing/run_git_oauth.py
```

**MCP/Docker Issues**:

```bash
# Health check
curl http://localhost:8000/health

# Reset services
docker-compose down && docker-compose up -d

# Check logs
docker-compose logs github-mcp
```

**Development Issues**:

```bash
# Reset environment
rm -rf venv/ && ./scripts/setup_env.sh

# Clear cache
rm -rf .pytest_cache/ __pycache__/
```

## 📏 Code Quality & Standards (MANDATORY)

### Pre-Development Checklist

**BEFORE writing any code, ensure:**

```bash
# 1. Pre-commit hooks installed
pre-commit install

# 2. Environment up-to-date
uv sync --dev

# 3. Verify tools work
uv run ruff --version && uv run mypy --version
```

### Development Workflow (ALWAYS follow)

```bash
# 1. Format code as you write
uv run ruff format .

# 2. Fix linting issues
uv run ruff check . --fix

# 3. Type check
uv run mypy src/

# 4. Run tests before commit
uv run pytest --cov=src

# 5. Pre-commit will auto-run on git commit
git add . && git commit -m "your message"
```

### Type Annotations (REQUIRED)

```python
# ✅ CORRECT - All public functions must have type hints
def process_file(path: str, content: str | None = None) -> dict[str, Any]:
    """Process a file with optional content."""
    return {"path": path, "size": len(content or "")}

# ✅ CORRECT - Use modern union syntax (Python 3.10+)
def get_config(env: str) -> dict[str, str] | None:
    pass

# ❌ WRONG - Missing type hints
def process_file(path, content=None):
    pass

# ❌ WRONG - Old union syntax
def get_config(env: str) -> Union[dict[str, str], None]:
    pass
```

### Error Handling Standards

```python
# ✅ CORRECT - Use project error classes
from src.utils.error_handler import ValidationError, SecurityError

def validate_input(data: str) -> str:
    if not data:
        raise ValidationError("Data cannot be empty", field="data", value=data)
    return data.strip()

# ✅ CORRECT - Chain exceptions with 'from'
try:
    result = risky_operation()
except ApiError as e:
    raise ProcessingError(f"Failed to process: {e}") from e

# ❌ WRONG - Generic exceptions
def validate_input(data):
    if not data:
        raise Exception("Bad data")
```

### Import Organization (Auto-formatted by ruff)

```python
# Standard library imports
import os
import sys
from pathlib import Path
from typing import Any

# Third-party imports
import requests
from pydantic import BaseModel

# Local imports
from src.utils.logger import get_logger
from src.config.settings import Settings
```

### Tool Decorator Pattern (Strands)

```python
# ✅ CORRECT - Use proper Strands tool decorator
from strands import tool

@tool
def read_configuration(config_path: str) -> dict[str, Any]:
    """Read configuration from file.

    Args:
        config_path: Path to configuration file

    Returns:
        Configuration dictionary

    Raises:
        FileNotFoundError: If config file doesn't exist
        ValidationError: If config format is invalid
    """
    # Implementation here
    pass

# ❌ WRONG - Missing docstring or type hints
@tool
def read_config(path):
    pass
```

### Security Patterns (CRITICAL)

```python
# ✅ CORRECT - Always validate paths
from src.utils.error_handler import validate_file_path

def read_user_file(path: str) -> str:
    validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)
    # Safe to read file

# ✅ CORRECT - Use settings for limits
if file_size > Settings.MAX_FILE_SIZE:
    raise ValidationError(f"File too large: {file_size}")

# ❌ WRONG - No validation
def read_user_file(path: str) -> str:
    with open(path) as f:  # Dangerous!
        return f.read()
```

### IDE Configuration

**VS Code Settings** (`.vscode/settings.json`):

```json
{
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
      "source.fixAll.ruff": "explicit"
    }
  },
  "python.analysis.typeCheckingMode": "strict",
  "editor.rulers": [88]
}
```

**Required Extensions**:

- Ruff (charliermarsh.ruff)
- Pylance (ms-python.pylance)
- MyPy Type Checker (ms-python.mypy-type-checker)

### Git Commit Standards

```bash
# ✅ CORRECT - Conventional commits
git commit -m "feat: add Jira OAuth integration"
git commit -m "fix: resolve mypy type errors in auth module"
git commit -m "docs: update API reference for file tools"

# ❌ WRONG - Vague messages
git commit -m "updates"
git commit -m "fix stuff"
```

### When Pre-commit Fails

```bash
# 1. Read the error output carefully
git commit -m "your message"  # Will show specific errors

# 2. Fix ruff issues
uv run ruff check . --fix

# 3. Fix mypy issues (check pyproject.toml config)
uv run mypy src/

# 4. For import errors, add to pyproject.toml:
# [[tool.mypy.overrides]]
# module = ["problematic_module.*"]
# ignore_missing_imports = true

# 5. Re-commit after fixes
git add . && git commit -m "your message"
```

### Code Review Checklist

**Before submitting PR:**

- [ ] All pre-commit hooks pass
- [ ] Test coverage >80%
- [ ] Type hints on all public functions
- [ ] Security validations in place
- [ ] Error handling with proper exception chaining
- [ ] Docstrings follow project patterns
- [ ] No hardcoded secrets or paths

## 📝 Code Patterns and Examples

**File Operations** (use existing patterns):

```python
# Always use FileTools class
from src.agent.tools.file_tools import FileTools
file_tools = FileTools()
result = file_tools.read_file("path/to/file.py")  # Auto-validates paths
```

**GitHub Operations** (via MCP):

```python
# Use agent's MCP integration
agent = CodeAssistantAgent()
repos = await agent.list_repositories("username")
file_content = await agent.get_repository_file("owner", "repo", "README.md")
```

**Error Handling** (follow existing patterns):

```python
from src.utils.error_handler import handle_error, AgentError
try:
    # operation
except Exception as e:
    handle_error(e, context="operation_name")
    raise AgentError(f"Operation failed: {str(e)}") from e
```

---

## 🔗 Important Links and References

- **Strands SDK Docs**: Use for agent patterns and MCP integration
- **OAuth Flows**: See `src/auth/flows/` for GitHub/Jira patterns
- **Test Examples**: Check `tests/` for integration patterns
- **Sub-Agents**: `.claude/agents/` for specialized Claude agents

---

**ALWAYS**: Follow security practices, use existing patterns, maintain test coverage, and validate all inputs.
