# 🚀 Code Assistant - Developer Guide

**Version**: 0.1.0  
**Framework**: Strands Agents SDK + AWS Bedrock  
**Last Updated**: 2025-08-28

## 🚀 Quick Start Development

### Environment Setup
```bash
# 1. Clone and setup
git clone <repository> && cd code-assistant
uv sync  # Modern Python package manager

# 2. Get AWS credentials  
aws sso login --profile wealth-dev-au

# 3. Configure environment (optional)
cp .env.example .env  # Edit as needed

# 4. Verify setup
make validate && make run
```

---

## 🔄 Development Workflow

### Daily Development Cycle
```bash
# 1. Start fresh
git pull origin main
make check          # Run quality pipeline

# 2. Development
make run            # Start interactive agent for testing
# Code changes...

# 3. Quality gates
make fmt lint type test   # Format, lint, type check, test
make validate            # Environment validation

# 4. Commit
git add . && git commit -m "feat: description"
```

### Branch Strategy
```bash
# Feature development
git checkout -b feature/new-capability
# Work on feature
git commit -m "feat: implement new capability"

# Quality check before push
make check && git push origin feature/new-capability
```

---

## 🛠️ Make Commands Reference

### Essential Commands
```bash
# Development
make run                    # Start interactive agent
make run-cmd CMD="help me"  # Single command execution
make run-health            # System health check

# Quality Pipeline
make check                 # Complete quality pipeline
make fmt                   # Format code with ruff
make lint                  # Lint code with ruff  
make type                  # Type check with pyright
make test                  # Run pytest with coverage

# Validation
make validate              # Environment validation
make validate-fast         # Quick validation (no agent init)
make validate-imports      # Import health check
make validate-env          # Dependencies check
make validate-agent        # Agent initialization check

# Authentication
make oauth-github          # GitHub OAuth browser flow
make oauth-github-device   # GitHub OAuth device flow  
make oauth-check           # Check authentication status

# Cleanup
make clean                 # Remove build artifacts
make clean-cache           # Clear Python cache
```

### Advanced Commands
```bash
# Docker operations
make docker-build          # Build containers
make docker-up             # Start services
make docker-down           # Stop services

# Testing variations
make test-unit             # Unit tests only
make test-integration      # Integration tests only
make test-coverage         # Generate coverage report
```

---

## 🧪 Testing Strategy

### Test Categories
```bash
# Unit Tests (fast, isolated)
pytest tests/test_code_agent.py -v
pytest tests/test_file_tools.py -v
pytest tests/test_github_tools.py -v

# Integration Tests (real services)
pytest tests/test_integration.py -v
pytest tests/test_repo_management.py -v

# Security Tests (validation, auth)
pytest tests/ -k "security or auth" -v

# Coverage Analysis
pytest --cov=src --cov-report=html
open htmlcov/index.html
```

### Test Development Patterns
```python
# Unit test example
class TestCodeAssistantAgent:
    @pytest.fixture
    def mock_settings(self):
        settings = Mock()
        settings.AGENT_MODEL = "claude-3-sonnet"
        return settings

    @pytest.mark.asyncio
    async def test_agent_creation(self, mock_settings):
        # Arrange, Act, Assert pattern
        pass

# Integration test example  
@pytest.mark.integration
class TestGitHubIntegration:
    async def test_real_github_api(self):
        # Test with real GitHub MCP server
        pass
```

---

## 🏗️ Architecture Development

### Adding New Features

#### 1. Tool Development
```python
# src/agent/tools/new_tools.py
@tool
def new_operation(param: str) -> str:
    """
    New tool description for LLM understanding.
    
    Args:
        param: Parameter description
        
    Returns:
        Operation result
    """
    # Implement with proper error handling
    return f"Result: {param}"
```

#### 2. Service Integration
```python
# src/agent/new_service.py
class NewService:
    def __init__(self):
        self.client = NewAPIClient()
    
    async def perform_operation(self) -> dict[str, Any]:
        # Implement with async patterns
        pass
```

#### 3. Authentication Extension
```python
# src/auth/flows/new_flow.py
class NewOAuthFlow:
    def start_flow(self) -> dict:
        # Implement OAuth flow
        pass
    
    def complete_flow(self, code: str) -> OAuthToken:
        # Complete authentication
        pass
```

### Configuration Changes
```python
# src/config/settings.py - Add new settings
NEW_SERVICE_URL: str = os.getenv("NEW_SERVICE_URL", "default")
NEW_SERVICE_TIMEOUT: int = int(os.getenv("NEW_SERVICE_TIMEOUT", "30"))

@classmethod
def _validate_new_service(cls) -> bool:
    # Add validation logic
    pass
```

---

## 🔐 Security Development

### Security Checklist for New Features
```bash
✅ Input validation implemented
✅ Path traversal protection added
✅ Authentication required where appropriate
✅ Audit logging added for sensitive operations
✅ Error messages don't leak sensitive information
✅ Secure defaults configured
✅ Security tests written
```

### Security Testing
```python
# Test input validation
def test_path_traversal_protection():
    with pytest.raises(SecurityError):
        read_file("../../../etc/passwd")

# Test authentication
def test_requires_valid_token():
    with pytest.raises(AuthenticationError):
        service.protected_operation()

# Test audit logging
def test_security_event_logged(caplog):
    perform_sensitive_operation()
    assert "SECURITY_EVENT" in caplog.text
```

---

## 📊 Code Quality Standards

### Quality Gates
```bash
# Pre-commit requirements
ruff check .        # No linting violations
ruff format .       # Proper code formatting  
pyright src/        # No type errors
pytest             # All tests pass
coverage ≥80%      # Minimum coverage threshold
```

### Code Review Guidelines

#### What to Review
- **Functionality**: Does the code work as intended?
- **Security**: Are there security implications?
- **Performance**: Are there performance concerns?
- **Maintainability**: Is the code readable and maintainable?
- **Testing**: Are there adequate tests?

#### Common Issues to Check
```python
# ❌ Bad: No input validation
def process_file(path):
    with open(path) as f:
        return f.read()

# ✅ Good: Proper validation
def process_file(path: str) -> str:
    validate_file_path(path)
    with open(path, encoding="utf-8") as f:
        return f.read()
```

---

## 🐙 GitHub Integration Development

### MCP Client Extension
```python
# Extending GitHub MCP functionality
class GitHubMCPClient:
    async def new_github_operation(self, **kwargs) -> dict:
        """Add new GitHub operation via MCP."""
        client, _ = await self.ensure_connection()
        result = await client.call_tool("new_operation", kwargs)
        return _extract_result_content(result)
```

### OAuth Flow Testing
```bash
# Test OAuth flows
python scripts/testing/run_git_oauth.py --mode redirect --user-id test
python scripts/testing/run_git_oauth.py --mode device --user-id test

# Verify token storage
python scripts/testing/check_token_and_mcp.py
```

---

## 🔍 Debugging & Troubleshooting

### Debug Mode Development
```bash
# Run with debug logging
LOG_LEVEL=DEBUG make run

# Skip environment validation for debugging
make run SKIP_ENV_CHECK=true

# Debug specific component
python -c "
from src.auth.token_resolver import TokenResolver
import asyncio
resolver = TokenResolver()
print(asyncio.run(resolver.get_token_info()))
"
```

### Common Development Issues

#### 1. Import Errors
```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Verify installation
pip list | grep strands-agents

# Reinstall in development mode
pip install -e .
```

#### 2. Authentication Issues
```bash
# Check AWS credentials
aws sts get-caller-identity

# Verify GitHub token
curl -H "Authorization: Bearer $GITHUB_PAT" https://api.github.com/user

# Test OAuth flow
make oauth-check
```

#### 3. MCP Connection Issues
```bash
# Check MCP server health
curl http://localhost:8000/health

# Reset MCP services
docker-compose down && docker-compose up -d

# Check MCP logs
docker-compose logs github-mcp
```

---

## 📝 Documentation Development

### Documentation Standards
- **API docs**: All public APIs documented with docstrings
- **Examples**: Working code examples for all features
- **Security**: Security considerations documented
- **Cross-references**: Links between related components

### Documentation Updates
```bash
# After adding new features
1. Update API_REFERENCE.md with new APIs
2. Update PROJECT_INDEX.md structure if needed
3. Add examples to README.md
4. Update CLAUDE.md with project-specific patterns
```

---

## 🚀 Release Process

### Version Management
```bash
# Update version in pyproject.toml
# Update CHANGELOG.md
# Tag release
git tag v0.2.0 && git push origin v0.2.0
```

### Pre-release Checklist
```bash
✅ All tests pass (make test)
✅ Quality checks pass (make check)  
✅ Documentation updated
✅ Security review completed
✅ Performance regression tests pass
✅ Example workflows tested
✅ Release notes written
```

---

## 🛡️ Production Considerations

### Environment Configuration
```bash
# Production settings
AWS_REGION=production-region
AGENT_MODEL=anthropic.claude-3-5-sonnet-20241022-v2:0
GITHUB_READ_ONLY=true
LOG_LEVEL=INFO
MAX_FILE_SIZE=10485760
```

### Monitoring & Observability
```python
# Add observability to new features
logger.info("Operation started", extra={
    "operation": "new_feature",
    "user_id": user_id,
    "timestamp": datetime.utcnow().isoformat()
})

# Performance monitoring
start_time = time.time()
# ... operation ...
duration = time.time() - start_time
logger.info(f"Operation completed in {duration:.2f}s")
```

---

## 📞 Getting Help

### Resources
- **[README.md](../README.md)**: Setup and usage guide
- **[CLAUDE.md](../CLAUDE.md)**: Project-specific instructions  
- **[API_REFERENCE.md](./API_REFERENCE.md)**: Complete API documentation
- **[ANALYSIS_REPORT.md](../ANALYSIS_REPORT.md)**: Code quality analysis

### Support Channels
```bash
# Check project health
make run-health

# Validate environment  
make validate

# Debug with verbose logging
DEBUG=true make run
```

Built with ❤️ for developers by developers.