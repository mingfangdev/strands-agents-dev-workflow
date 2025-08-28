# 📚 Code Assistant - Project Documentation Index

**Version**: 0.1.0  
**Framework**: Strands Agents SDK + AWS Bedrock  
**Architecture Score**: 89/100 (Excellent)  
**Last Updated**: 2025-08-28

## 🎯 Quick Navigation

| 📖 Documentation | 🔗 Link | 📝 Description |
|------------------|---------|-----------------|
| **🚀 Quick Start** | [README.md](../README.md) | Fast setup guide and usage examples |
| **⚙️ Project Setup** | [CLAUDE.md](../CLAUDE.md) | Claude Code instructions and configuration |
| **📊 Quality Analysis** | [ANALYSIS_REPORT.md](../ANALYSIS_REPORT.md) | Comprehensive code quality assessment |
| **🔌 API Reference** | [API_REFERENCE.md](./API_REFERENCE.md) | Complete API documentation |
| **🔄 Developer Guide** | [DEVELOPER_GUIDE.md](./DEVELOPER_GUIDE.md) | Development workflow and patterns |
| **🤖 Sub-Agents** | [.claude/agents/](../.claude/agents/) | Specialized agent configurations |
| **🧪 Testing Guide** | [Testing](#-testing-documentation) | Test strategies and coverage |
| **🏗️ Architecture** | [Architecture](#-architecture-documentation) | System design and patterns |

---

## 📁 Project Structure Overview

```
code-assistant/
├── 📊 ANALYSIS_REPORT.md          # Comprehensive quality analysis (89/100)
├── 📖 README.md                   # Main documentation and setup guide
├── ⚙️ CLAUDE.md                   # Claude Code project instructions
├── 🔧 pyproject.toml              # Python project configuration
│
├── 🤖 .claude/agents/             # Specialized Sub-Agents
│   ├── quality-guardian.md        # Code quality and linting specialist
│   ├── strands-architect.md       # Strands SDK and architecture expert
│   └── test-specialist.md         # Testing strategies and coverage
│
├── 📚 docs/                       # Documentation directory
│   ├── PROJECT_INDEX.md           # This index file
│   ├── PROJECT_ANALYSIS.md        # Technical analysis
│   ├── HOOKS_SETUP.md             # Git hooks configuration
│   └── REPORT.md                  # Additional reports
│
├── 🧠 src/                        # Main source code
│   ├── agent/                     # Core agent components
│   ├── auth/                      # Authentication & OAuth
│   ├── config/                    # Configuration management
│   └── utils/                     # Utility modules
│
├── 🧪 tests/                      # Test suite
├── 📜 scripts/                    # Utility scripts
├── 🏗️ examples/                   # Usage examples
├── 🐳 docker-compose.yml          # Container orchestration
└── 📦 requirements.txt            # Dependencies
```

---

## 🎯 Core Documentation

### 🚀 Getting Started
- **[README.md](../README.md)** - Complete setup guide with 3-command start
- **[.env.example](../.env.example)** - Environment configuration template
- **[Makefile](../Makefile)** - Development workflow commands

### ⚙️ Configuration & Setup
- **[CLAUDE.md](../CLAUDE.md)** - Project-specific Claude Code instructions
- **[pyproject.toml](../pyproject.toml)** - Python dependencies and tooling
- **[docker-compose.yml](../docker-compose.yml)** - Container configuration

### 📊 Quality & Analysis
- **[ANALYSIS_REPORT.md](../ANALYSIS_REPORT.md)** - Comprehensive quality assessment
  - Architecture: 92/100 (Excellent)
  - Security: 94/100 (Excellent) 
  - Performance: 85/100 (Good)
  - Quality: 87/100 (Good)

---

## 🤖 Sub-Agent Documentation

### Specialized Agents
Located in `.claude/agents/`, these agents provide focused expertise:

| Agent | Purpose | Tools | Focus Area |
|-------|---------|-------|------------|
| **[quality-guardian](../.claude/agents/quality-guardian.md)** | Code quality & linting | file_tools | Ruff, mypy, validation |
| **[strands-architect](../.claude/agents/strands-architect.md)** | Architecture & SDK | file_tools, github_tools | Strands patterns, design |
| **[test-specialist](../.claude/agents/test-specialist.md)** | Testing strategies | file_tools | Pytest, coverage, mocking |

### Agent Collaboration Matrix
```
Quality Guardian ←→ Strands Architect ←→ Test Specialist
     ↓                      ↓                    ↓
  Linting              Architecture           Testing
  Validation           SDK Patterns          Coverage
  Standards            Security              Quality
```

---

## 🏗️ Architecture Documentation

### Core Components

#### 🧠 Agent Layer (`src/agent/`)
- **[code_agent.py](../src/agent/code_agent.py)** - Main agent orchestration
- **[agent_factory.py](../src/agent/agent_factory.py)** - Agent creation patterns
- **[github_mcp_client.py](../src/agent/github_mcp_client.py)** - MCP integration
- **[request_processor.py](../src/agent/request_processor.py)** - Request handling

#### 🔐 Authentication Layer (`src/auth/`)
- **[token_resolver.py](../src/auth/token_resolver.py)** - Multi-method token resolution
- **[secure_storage.py](../src/auth/secure_storage.py)** - Platform-aware secure storage
- **[flows/](../src/auth/flows/)** - OAuth 2.0 implementations (GitHub, Jira)
- **[clients/](../src/auth/clients/)** - API client implementations

#### ⚙️ Configuration Layer (`src/config/`)
- **[settings.py](../src/config/settings.py)** - Environment-based configuration
- **[mcp_config.json](../src/config/mcp_config.json)** - MCP server configuration

#### 🛠️ Utilities (`src/utils/`)
- **[error_handler.py](../src/utils/error_handler.py)** - Structured exception handling
- **[logger.py](../src/utils/logger.py)** - Structured logging with security events
- **[playground.py](../src/utils/playground.py)** - Temporary code testing environment

#### 🔧 Tools (`src/agent/tools/`)
- **[file_tools.py](../src/agent/tools/file_tools.py)** - Secure file operations with validation

### Design Patterns Implemented
- **Factory Pattern**: Agent creation and dependency injection
- **Strategy Pattern**: Multi-method authentication with fallbacks
- **Observer Pattern**: Health checking and logging
- **Template Method**: OAuth flows with platform-specific implementations

---

## 🧪 Testing Documentation

### Test Structure
```
tests/
├── test_code_agent.py          # Core agent functionality
├── test_file_tools.py          # File operation security
├── test_github_tools.py        # GitHub integration
├── test_integration.py         # End-to-end workflows
└── test_repo_management.py     # Repository operations
```

### Test Categories
- **Unit Tests**: Individual component isolation (target >90% coverage)
- **Integration Tests**: MCP and OAuth flow testing
- **Security Tests**: Input validation and path traversal protection
- **Error Handling Tests**: Exception scenarios and recovery

### Quality Standards
- **Coverage**: >80% required, >90% for core agent logic
- **Performance**: Unit tests <100ms, integration <5s
- **Reliability**: No flaky tests, deterministic outcomes

---

## 📜 Scripts & Automation

### Development Scripts (`scripts/`)
- **[run_agent.py](../scripts/run_agent.py)** - Main entry point
- **[validate.py](../scripts/validate.py)** - Environment validation
- **[setup_env.sh](../scripts/setup_env.sh)** - Environment setup automation

### Testing Scripts (`scripts/testing/`)
- **[run_git_oauth.py](../scripts/testing/run_git_oauth.py)** - GitHub OAuth flows
- **[run_jira_oauth.py](../scripts/testing/run_jira_oauth.py)** - Jira OAuth flows
- **[check_token_and_mcp.py](../scripts/testing/check_token_and_mcp.py)** - Authentication validation

### Development Workflow
```bash
make run          # Start interactive agent
make check        # Full quality pipeline (format, lint, type, test)
make oauth-github # GitHub authentication setup
make validate     # Environment validation
```

---

## 🔐 Security Documentation

### Security Features Implemented
- **Input Validation**: Path traversal protection, file extension validation
- **Secure Storage**: Platform-specific keychain integration with encryption fallback
- **OAuth 2.0 with PKCE**: Browser and device flows with CSRF protection
- **Audit Logging**: Security events with structured logging
- **Safe Defaults**: Read-only mode, file size limits, permission checks

### Security Controls Checklist
| Control | Status | Implementation |
|---------|--------|----------------|
| Input Validation | ✅ | Path traversal protection, extension validation |
| Authentication | ✅ | Multi-method OAuth with secure token storage |
| Authorization | ✅ | GitHub PAT and OAuth with proper scopes |
| Data Protection | ✅ | Keychain storage with encryption fallback |
| Audit Logging | ✅ | Security events with severity levels |
| Error Handling | ✅ | No information leakage in error messages |
| Secure Defaults | ✅ | Read-only mode, file size limits |

---

## 📊 Performance Documentation

### Performance Characteristics
- **Async Implementation**: Proper async/await throughout MCP operations
- **Connection Pooling**: MCP client reuse with lifecycle management
- **Token Caching**: 5-minute buffer for refresh optimization
- **Resource Limits**: 10MB file size limit prevents memory exhaustion
- **Retry Mechanisms**: Exponential backoff for resilient operations

### Optimization Features
- **Connection Pooling**: GitHub API connection reuse
- **Request Retry**: Exponential backoff for reliability
- **Efficient Error Handling**: Structured exceptions with context
- **Caching**: Token caching with intelligent refresh

---

## 🔗 Cross-References & Dependencies

### External Dependencies
- **[Strands Agents SDK](https://github.com/strands-agents)** - Core agent framework
- **[AWS Bedrock](https://docs.aws.amazon.com/bedrock/)** - AI model access
- **[GitHub MCP Server](https://github.com/github/github-mcp-server)** - GitHub integration

### Internal Dependencies
```
Agent Layer
    ↓
Auth Layer ←→ Config Layer ←→ Utils Layer
    ↓              ↓              ↓
External APIs  Settings     Error Handling
```

### API Integrations
- **GitHub API v4**: Repository and issue management via MCP
- **AWS Bedrock**: Claude model access for AI processing
- **OAuth 2.0**: GitHub and Atlassian authentication

---

## 🎯 Quick Reference Commands

### Essential Commands
```bash
# Development
make run                    # Start interactive agent
make check                  # Quality pipeline
make fmt lint type test     # Individual quality checks

# Authentication
make oauth-github          # GitHub OAuth setup
make oauth-check           # Verify authentication

# Environment
make validate              # Environment validation
make run-health           # System health check
```

### File Locations
```bash
# Configuration
.env                       # Environment variables
CLAUDE.md                  # Claude Code instructions
pyproject.toml            # Python configuration

# Documentation
README.md                  # Main documentation
ANALYSIS_REPORT.md        # Quality analysis
docs/PROJECT_INDEX.md     # This index

# Agents
.claude/agents/           # Sub-agent configurations
```

---

## 📝 Documentation Maintenance

### Update Frequency
- **Project Index**: Updated with major structural changes
- **API Documentation**: Updated with interface changes
- **Quality Analysis**: Regenerated with significant code changes
- **Sub-Agent Configs**: Updated when agent capabilities change

### Quality Standards
- **Accuracy**: All documentation verified against current implementation
- **Completeness**: All public APIs and major components documented
- **Clarity**: Clear examples and cross-references provided
- **Currency**: Documentation kept up-to-date with code changes

---

**📞 For More Information**:
- 📧 Technical questions: Check [CLAUDE.md](../CLAUDE.md) for project-specific guidance
- 🐛 Issues: Review [ANALYSIS_REPORT.md](../ANALYSIS_REPORT.md) for known issues
- 🤝 Contributing: See [README.md](../README.md) development guidelines

Built with ❤️ using Strands Agents SDK and AWS Bedrock.