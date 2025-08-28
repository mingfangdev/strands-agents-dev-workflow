# 🤖 Strands Agents Workflow

A modern, user-friendly AI assistant built with Strands Agents SDK that combines powerful file operations with seamless GitHub and Jira integration via OAuth authentication and MCP (Model Context Protocol) server.

## 🚀 Super Fast Setup

**Get running in 30 seconds:**

```bash
# 1. Clone and install
git clone git@github.com:mingfangdev/strands-agents-workflow.git && cd strands-agents-workflow
uv sync

# 2. Run (automatically gets AWS credentials and starts agent)
make run
```

**That's it!** The `make run` command will:

- ✅ Automatically get AWS credentials (`aws sso login --profile wealth-dev-au`)
- ✅ Validate your environment
- ✅ Start the interactive assistant

**Optional Integrations**:

- GitHub: `make setup-gh-token`
- Jira: `make setup-jira-token`

```
🤖 Strands Agents Workflow
Type 'help' for available commands, 'quit' to exit
──────────────────────────────────────────────────

> List files in the current directory
> Read package.json and explain the dependencies
> Help me write a Python script
```

**Optional**: Add integrations:

- GitHub: `make setup-gh-token`
- Jira: `make setup-jira-token`

---

## 💬 What Can I Ask? - Example Questions

### 🗂️ **File & Code Operations**

```
"List all Python files in the src directory"
```

### 🐙 **GitHub Integration**

```
"Show me my recent repositories"
```

### 🎫 **Jira Integration**

```
"Show me all my assigned Jira tickets"
```

### 🔍 **Smart Analysis**

```
"Analyze the security patterns in the authentication module"
```

### 🛠️ **Development Workflows**

```
"Help me find all TODO comments in the codebase"
```

> **💡 Tip**: You can combine requests! For example: _"Find all TODO comments and create Jira tickets for them"_

---

## 🚀 Features

### Core Capabilities

- **Intelligent Environment Setup**: Automatic validation with sensible defaults
- **Beautiful CLI Interface**: Color-coded interface with clear visual separation
- **File Operations**: Secure read/write operations with path traversal protection
- **GitHub Integration**: Complete GitHub API access via MCP Server
- **Jira Integration**: Full Jira OAuth with issue management, projects, and Service Desk
- **Production Security**: Input validation, error handling, and comprehensive logging
- **Flexible Authentication**: Support for GitHub PAT/OAuth and Jira OAuth flows
- **Human-Friendly Errors**: Clear error messages with actionable solutions

### Technical Highlights

- **Strands Agents SDK**: Built on the robust Strands Agents framework
- **AWS Bedrock Integration**: Powered by Claude 3.5 Sonnet and other advanced models
- **Modular Architecture**: Clean separation of concerns with comprehensive testing
- **Smart Configuration**: Minimal setup required with intelligent defaults
- **Production Logging**: Structured logging with security event tracking
- **Environment Validation**: Pre-flight checks with helpful guidance

## 📁 Project Structure

```
strands-agents-workflow/
├── src/
│   ├── agent/
│   │   ├── code_agent.py          # Core agent logic
│   │   └── tools/
│   │       ├── file_tools.py      # File operation tools
│   │       ├── github_tools.py    # GitHub MCP integration
│   │       └── jira_tools.py      # Jira OAuth integration
│   ├── config/
│   │   ├── settings.py            # Configuration management
│   │   └── mcp_config.json        # GitHub MCP server config
│   └── utils/
│       ├── logger.py              # Logging utilities
│       └── error_handler.py       # Error handling framework
├── tests/                         # Comprehensive test suite
├── scripts/
│   ├── run_agent.py              # Main entry point
│   └── setup_env.sh              # Environment setup
├── docker-compose.yml            # Docker services
├── Dockerfile                    # Agent container
└── requirements.txt              # Python dependencies
```

## 🛠️ Quick Start

### Prerequisites

- Python 3.12+
- AWS Account with Bedrock access
- `aws sso login --profile wealth-dev-au` for AWS SSO (recommended) OR manual AWS credentials
- GitHub Personal Access Token OR GitHub OAuth App (optional - for GitHub features)
- Atlassian account with Jira access OR Jira OAuth App (optional - for Jira features)

### 1. Clone and Setup

```bash
# Clone repository
git clone git@github.com:mingfangdev/strands-agents-workflow.git
cd strands-agents-workflow

# Install with uv (recommended)
uv sync

# Or use pip
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
```

### 2. Get AWS Credentials

**Recommended approach** - Use AWS SSO:

```bash
# Configure AWS SSO profile (first time only)
aws configure sso

# Get AWS credentials via SSO
aws sso login --profile wealth-dev-au

# Verify AWS credentials are working
aws sts get-caller-identity --profile wealth-dev-au
```

### 3. Run the Agent

**That's it!** The agent will automatically validate your environment and guide you through any missing setup:

```bash
# Quick start - most settings have sensible defaults
make run

# Or directly
uv run python scripts/run_agent.py --interactive
```

### 🎨 Beautiful Interface

The Strands Agents Workflow features a modern, color-coded CLI interface:

```
🤖 Strands Agents Workflow
Type 'help' for available commands, 'quit' to exit
──────────────────────────────────────────────────

> hi

 Assistant
Hello! I'm your Strands Agents Workflow and I can help you with various tasks...
──────────────────────────────────────────────────

> help

📖 Available Commands
──────────────────────
  help, h        Show this help
  tools          List available tools
  health         Run health check
  quit, exit, q  Exit the assistant

💡 Usage
──────────────────────
  Just type your request in natural language
  Examples:
    • List files in the current directory
    • Show my GitHub repositories
```

### 🔧 Configuration (Optional)

Most settings have intelligent defaults. Only customize what you need:

```bash
# Copy example configuration (optional)
cp .env.example .env

# Edit only the settings you want to change
# All settings are optional with sensible defaults
```

**Essential settings** (if not using defaults):

```bash
# AWS region (defaults to ap-southeast-2)
AWS_REGION=ap-southeast-2

# AI model (defaults to Claude 3.5 Sonnet)
AGENT_MODEL=anthropic.claude-3-5-sonnet-20241022-v2:0

# GitHub integration (optional)
GITHUB_PAT=your_github_personal_access_token
```

## 🎯 Usage Examples

### File Operations

```bash
> Read the file src/config/settings.py
> Write a new file called test.txt with content "Hello World"
> List all Python files in the src directory
> Get information about the README.md file
```

### GitHub Integration (Optional)

```bash
> List repositories for user 'octocat'
> Get the README.md file from microsoft/vscode
> Search for Python repositories related to machine learning
```

### Jira Integration (OAuth Enabled)

```bash
> Show me all my assigned Jira tickets that are in progress
> Create a new bug ticket in project WAF with high priority
> Search for all tickets related to authentication in the last month
> Add a progress comment to ticket WAF-123 with current status
> List all available Jira projects I can access
> Show me the service desk queue for customer support requests
```

### Built-in Commands

```bash
> help          # Show available commands
> tools         # List available tools
> health        # Run system health check
> validate      # Validate environment configuration
> quit          # Exit the assistant
```

## 🔐 Authentication Methods

The Strands Agents Workflow supports **4 different authentication methods** for GitHub access, providing flexibility for different environments and security requirements.

> **🚀 Quick Start**: For immediate setup, use a [Personal Access Token](#1-github-personal-access-token-pat---simplest). For production security, use [OAuth 2.0 Browser Flow](#2-oauth-20-browser-flow---most-secure).

### Authentication Methods Overview

| Method                                                                  | Security   | Setup Difficulty | Best For                     | Browser Required |
| ----------------------------------------------------------------------- | ---------- | ---------------- | ---------------------------- | ---------------- |
| [Personal Access Token](#1-github-personal-access-token-pat---simplest) | ⭐⭐⭐     | ⭐               | Development, Quick Start     | ❌               |
| [OAuth 2.0 Browser Flow](#2-oauth-20-browser-flow---most-secure)        | ⭐⭐⭐⭐⭐ | ⭐⭐⭐           | Production, Maximum Security | ✅               |
| [OAuth 2.0 Device Flow](#3-oauth-20-device-flow---headlesscli)          | ⭐⭐⭐⭐⭐ | ⭐⭐⭐           | Headless, CI/CD, SSH         | ❌               |
| [GitHub CLI Token](#4-github-cli-token---developer-friendly)            | ⭐⭐⭐⭐   | ⭐⭐             | Developers with `gh` CLI     | ❌               |

### 1. GitHub Personal Access Token (PAT) - Simplest

**Best for**: Personal development, quick setup

```bash
# Create token at https://github.com/settings/tokens
# Required scopes: repo, read:user, user:email

# Set in .env file
GITHUB_PAT=ghp_your_personal_access_token_here
```

**Usage:**

```bash
# Agent automatically uses PAT if available
python scripts/run_agent.py --interactive
```

### 2. OAuth 2.0 Browser Flow - Most Secure

**Best for**: Interactive environments, maximum security with PKCE

**Features:**

- ✅ OAuth 2.0 with PKCE (Proof Key for Code Exchange)
- ✅ Browser-based authorization
- ✅ Secure token storage in system keyring
- ✅ Automatic token refresh
- ✅ CSRF protection with state parameter

**Setup:**

```bash
# 1. Create GitHub OAuth App at https://github.com/settings/applications/new
# 2. Set Authorization callback URL: http://localhost:8080/oauth/callback
# 3. Add credentials to .env
GITHUB_CLIENT_ID=your_github_app_client_id
GITHUB_CLIENT_SECRET=your_github_app_client_secret
```

**Usage:**

```bash
# Interactive browser-based OAuth flow
make oauth-github

# Or direct command
python scripts/testing/run_git_oauth.py --mode redirect --user-id cli
```

**Flow Process:**

1. 🚀 App generates secure PKCE parameters and CSRF protection
2. 🌐 Opens browser to GitHub authorization page
3. 👤 User logs in and grants permissions
4. 📨 GitHub redirects to local callback server (localhost:8080)
5. 🔄 App exchanges authorization code for access token using PKCE verification
6. 💾 Token stored securely in system keyring (macOS Keychain, Windows Credential Manager, Linux keyring)

### 3. OAuth 2.0 Device Flow - Headless/CLI

**Best for**: Headless environments, SSH sessions, CI/CD pipelines

**Features:**

- ✅ No browser required
- ✅ Works in SSH/terminal sessions
- ✅ Same security as browser flow
- ✅ User-friendly code entry process

**Setup:** Same OAuth App credentials as browser flow

**Usage:**

```bash
# Device flow for headless environments
make oauth-github-device

# Or direct command
python scripts/testing/run_git_oauth.py --mode device --user-id cli
```

**Flow Process:**

1. 🔢 App requests device code from GitHub
2. 📱 Displays verification URL and user code (e.g., `ABCD-1234`)
3. 👤 User visits `https://github.com/login/device` and enters code
4. 🔄 App polls GitHub until user completes authorization
5. 💾 Token stored securely once authorized

### 4. GitHub CLI Token - Developer Friendly

**Best for**: Developers already using GitHub CLI

```bash
# Install and authenticate with GitHub CLI
gh auth login

# Agent automatically detects and uses gh token
python scripts/run_agent.py --interactive
```

## 🔄 Authentication Priority & Fallback

The agent tries authentication methods in this order:

1. **OAuth Token** (if previously authenticated via OAuth flows)
2. **Personal Access Token** (from `GITHUB_PAT` environment variable)
3. **GitHub CLI Token** (from `gh auth token` command)
4. **Fail** with clear instructions

```bash
# Check current authentication status
make oauth-check

# View stored tokens
python scripts/testing/check_token_and_mcp.py
```

## 🛡️ Security Features

### OAuth 2.0 with PKCE

- **PKCE (Proof Key for Code Exchange)**: Prevents authorization code interception
- **State Parameter**: CSRF protection against cross-site request forgery
- **Secure Random Generation**: Cryptographically secure token generation
- **Token Refresh**: Automatic refresh of expired tokens

### Secure Token Storage

- **System Keyring Integration**: Tokens stored in OS-native secure storage
- **Encrypted Storage**: All tokens encrypted at rest
- **User Isolation**: Separate token storage per user ID
- **Easy Revocation**: Simple token cleanup and revocation

### Security Best Practices

```python
# All OAuth flows implement:
code_verifier = secrets.token_bytes(32)          # Cryptographically secure
code_challenge = sha256(code_verifier)           # PKCE challenge
state = secrets.token_bytes(32)                  # CSRF protection
redirect_uri = "http://localhost:8080/oauth/callback"  # Localhost only
```

## 🚀 Quick Authentication Setup

### For Development (Fastest)

```bash
# 1. Get AWS credentials via SSO (recommended)
aws sso login --profile wealth-dev-au

# 2. Get a Personal Access Token
#    Visit: https://github.com/settings/tokens
#    Scopes: repo, read:user, user:email

# 3. Add to .env file
echo "GITHUB_PAT=ghp_your_token_here" >> .env

# 4. Test authentication
python scripts/run_agent.py --validate
```

### For Production (Most Secure)

```bash
# 1. Get AWS credentials via SSO
aws sso login --profile wealth-dev-au

# 2. Create GitHub OAuth App
#    Visit: https://github.com/settings/applications/new
#    Callback URL: http://localhost:8080/oauth/callback

# 3. Add OAuth credentials to .env
cat >> .env << EOF
GITHUB_CLIENT_ID=your_app_client_id
GITHUB_CLIENT_SECRET=your_app_client_secret
EOF

# 4. Authenticate via OAuth
make oauth-github

# 5. Verify authentication
make oauth-check
```

### For CI/CD (Device Flow)

```bash
# 1. Set up AWS credentials in CI environment
# 2. Use device flow in automated environments
python scripts/testing/run_git_oauth.py --mode device --user-id ci-server
```

## 📋 Authentication Commands

```bash
# OAuth browser flow (interactive)
make oauth-github

# OAuth device flow (headless)
make oauth-github-device

# Check authentication status
make oauth-check

# Revoke stored tokens
python scripts/testing/run_git_oauth.py --revoke --user-id default
```

## 🔧 Configuration

### Environment Variables

| Variable               | Description                    | Default                            | Required |
| ---------------------- | ------------------------------ | ---------------------------------- | -------- |
| `AWS_REGION`           | AWS region for Bedrock         | ap-southeast-2                     | No       |
| `AGENT_MODEL`          | AI model to use                | claude-3-5-sonnet-20241022-v2:0    | No       |
| `ENABLE_STREAMING`     | Enable streaming responses     | false                              | No       |
| `GITHUB_PAT`           | GitHub Personal Access Token   | None                               | No       |
| `GITHUB_CLIENT_ID`     | GitHub OAuth App Client ID     | None                               | No       |
| `GITHUB_CLIENT_SECRET` | GitHub OAuth App Client Secret | None                               | No       |
| `GITHUB_MCP_URL`       | GitHub MCP Server URL          | https://api.githubcopilot.com/mcp/ | No       |
| `GITHUB_READ_ONLY`     | Enable read-only mode          | false                              | No       |
| `MAX_FILE_SIZE`        | Maximum file size in bytes     | 10485760                           | No       |
| `LOG_LEVEL`            | Logging level                  | INFO                               | No       |

**Note**: AWS credentials are handled automatically via AWS SSO. All settings are optional with sensible defaults.

### Minimal Configuration Examples

**Basic Setup (AWS credentials only):**

```bash
# Get AWS credentials (only required step)
aws sso login --profile wealth-dev-au

# That's it! Run the agent
make run
```

**With GitHub Integration:**

```bash
# Get AWS credentials
aws sso login --profile wealth-dev-au

# Add GitHub token to .env
echo "GITHUB_PAT=ghp_your_token_here" >> .env

# Run the agent
make run
```

**Custom Model:**

```bash
# Get AWS credentials
aws sso login --profile wealth-dev-au

# Use a different model
echo "AGENT_MODEL=anthropic.claude-3-haiku-20240307-v1:0" >> .env

# Run the agent
make run
```

### GitHub MCP Server Configuration

The `src/config/mcp_config.json` file controls GitHub MCP server settings:

```json
{
  "servers": {
    "github": {
      "type": "http",
      "url": "http://localhost:8000/mcp/",
      "timeout": 30,
      "retry_attempts": 3
    }
  },
  "security": {
    "validate_ssl": true,
    "rate_limit": {
      "requests_per_minute": 60
    }
  }
}
```

## 🔒 Security Features

### Input Validation

- Path traversal protection for file operations
- File extension validation
- File size limits
- Parameter validation for all operations

### Security Logging

- Authentication failures
- Suspicious file operations
- Rate limiting events
- Permission denied events

### Safe Defaults

- Read-only mode for GitHub operations
- Restricted file extensions
- Maximum file size limits
- Secure credential handling

## 🧪 Testing

Run the complete test suite:

```bash
# All tests with coverage
uv run pytest --cov=src --cov-report=term-missing

# Unit tests only
uv run pytest tests/test_*.py -v

# Integration tests
uv run pytest tests/test_integration.py -v

# Quick quality check
make check  # Runs lint + type + test
```

Test categories:

- **Unit Tests**: Individual component testing
- **Integration Tests**: End-to-end workflow testing
- **Error Handling Tests**: Exception and error scenarios

### Code Quality

```bash
# Format and lint
make fmt         # Format with ruff
make lint        # Lint with ruff

# Type checking
make type        # Type check with pyright

# All quality checks
make check       # Format + lint + type + test
```

## 🐳 Docker Deployment

### Build and Run

```bash
# Build the application
docker-compose build

# Start all services
docker-compose up

# Start specific service
docker-compose up github-mcp
```

### Production Deployment

```bash
# Production mode
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## 📊 Monitoring and Logging

### Log Levels

- **DEBUG**: Detailed diagnostic information
- **INFO**: General operational information
- **WARNING**: Warning messages for attention
- **ERROR**: Error conditions
- **CRITICAL**: Serious error conditions

### Structured Logging

- Tool execution logs
- API call metrics
- Security events
- Performance metrics

### Health Checks

```bash
# Check agent status
python scripts/run_agent.py --status

# Validate environment
python scripts/run_agent.py --validate
```

## 🔧 Development

### Setup Development Environment

```bash
# Clone repository
git clone git@github.com:mingfangdev/strands-agents-workflow.git
cd strands-agents-workflow

# Install with development dependencies
uv sync

# Or use pip
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
```

### Available Commands

```bash
# Run the assistant
make run                    # Interactive mode
make run-cmd CMD="help me"  # Single command

# Development
make fmt                    # Format code with ruff
make lint                   # Lint code with ruff
make type                   # Type check with pyright
make test                   # Run tests
make check                  # All quality checks

# Authentication
make oauth-github          # GitHub OAuth flow
make oauth-check           # Check auth status

# Health checks
make run-health            # System health check
make validate              # Validate environment
```

### Code Quality Standards

- **Formatting**: `ruff format` for consistent code style
- **Linting**: `ruff check` for code quality
- **Type Checking**: `pyright` for type safety
- **Testing**: `pytest` with >80% coverage required

## 📈 Performance

### Optimization Features

- Connection pooling for GitHub API
- Request retry with exponential backoff
- Efficient error handling
- Caching for repeated operations

### Resource Management

- Configurable file size limits
- Memory usage monitoring
- Request rate limiting
- Timeout handling

## 🚨 Troubleshooting

### Environment Validation

The assistant automatically validates your environment and provides helpful guidance:

```bash
# Run environment validation
make run

# Example output:
🤖 Strands Agents Workflow - Environment Check
──────────────────────────────────────

✅ Ready to go! Your environment is configured

📦 Active Settings:
   🔑 AWS Bedrock access
   🌏 ap-southeast-2 region
   🧠 Claude 3.5 Sonnet
   ⚡ GitHub MCP integration

──────────────────────────────────────
🚀 Ready to start! Run: make run
```

### Common Issues

**1. AWS Credentials Missing**

```bash
❌ AWS credentials not found

🔧 Quick fix:
   Run: aws sso login --profile wealth-dev-au
   Or set: AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY

💡 Need help? Check the README for setup instructions
```

**Solution:**

```bash
# Get AWS credentials (recommended)
aws sso login --profile wealth-dev-au

# Verify they work
aws sts get-caller-identity --profile wealth-dev-au
```

**2. GitHub Features Not Available**

```bash
🔗 Available upgrades:
   • GitHub authentication (optional) - set GITHUB_PAT or run 'gh auth login'
```

**Solution:**

```bash
# Add GitHub token
echo "GITHUB_PAT=ghp_your_token_here" >> .env

# Or use GitHub CLI
gh auth login
```

**3. Module/Import Errors**

```bash
# Reinstall dependencies
uv sync

# Or with pip
pip install -e .
```

### Debug Mode

```bash
# Enable debug logging
uv run python scripts/run_agent.py --interactive --debug

# Check environment
uv run python scripts/run_agent.py --validate

# Skip environment validation (for debugging)
uv run python scripts/run_agent.py --interactive --skip-env-check
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guide
- Write comprehensive tests
- Update documentation
- Use type hints
- Add security considerations

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Strands Agents SDK](https://github.com/strands-agents/sdk-python) for the agent framework
- [GitHub MCP Server](https://github.com/github/github-mcp-server) for GitHub integration
- [AWS Bedrock](https://docs.aws.amazon.com/bedrock/) for AI model access

## 📞 Support

For support and questions:

- 📧 Email: support@codeagent.dev
- 📖 Documentation: [docs.codeagent.dev](https://docs.codeagent.dev)
- 🐛 Issues: [GitHub Issues](https://github.com/your-org/strands-agents-workflow/issues)

---

Built with ❤️ for developers by developers.
