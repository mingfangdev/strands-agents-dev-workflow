# Project Context

This is a production-ready AI Code Assistant built with Strands Agents SDK that combines secure file operations with comprehensive GitHub integration via MCP (Model Context Protocol) server.

## Project Overview
- **Name**: Code Assistant (v0.1.0)
- **Framework**: Strands Agents SDK with AWS Bedrock (Claude-3 models)
- **Languages**: Python 3.12+ with modern tooling (uv, ruff, pytest)
- **Integration**: GitHub MCP server for repository operations
- **Security Focus**: Production-ready with input validation, error handling, and comprehensive logging

## Current Focus
- **OAuth Integration**: GitHub and Jira OAuth 2.0 clients with PKCE support
- **MCP Simplification**: Consolidated GitHub tools into single generic MCP handler
- **Enhanced Security**: Token management, secure storage, and authentication flows
- **Claude Hooks**: TTS notifications, session management, and development experience enhancements

## Architecture
```
src/
├── agent/                    # Core AI agent logic
│   ├── code_agent.py        # Main agent with MCP integration
│   └── tools/               # Custom tools
│       └── file_tools.py    # Secure file operations
├── auth/                     # Authentication & OAuth
│   ├── clients/             # OAuth clients (GitHub, Jira)
│   ├── flows/               # Authentication flows
│   └── token_resolver.py    # Token management
├── config/                   # Configuration management
│   ├── settings.py          # Environment variables & validation
│   └── mcp_config.json      # MCP server configuration
└── utils/                    # Shared utilities
    ├── logger.py            # Structured logging
    ├── error_handler.py     # Error handling framework
    └── text_constants.py    # Reusable text constants
```

## Recent Work (Last 10 Commits)
- **d01515f**: Simplified GitHub tools creation by consolidating into single generic MCP handler
- **3b17d6b**: Implemented GitHub and Jira OAuth 2.0 clients with PKCE support
- **b4b44f6**: Removed fallback GitHub tools implementation for cleaner architecture
- **6c9da05**: Added comprehensive Jira MCP integration documentation and test scripts
- **5d31440**: Fixed .env git tracking and improved gitignore configuration
- **f4cb883**: Modernized Python project structure with uv, ruff, and enhanced tooling

## Key Features & Capabilities
- **File Operations**: Secure read/write with path traversal protection and size limits
- **GitHub Integration**: Repository access, issue management, file operations via MCP
- **OAuth Support**: GitHub and Jira OAuth 2.0 with PKCE for secure authentication
- **Production Security**: Input validation, comprehensive logging, safe defaults
- **Modern Tooling**: uv for dependency management, ruff for linting, pytest with coverage
- **Docker Support**: Containerized deployment with docker-compose

## Current Configuration
- **Models**: Claude-3.5-Sonnet (default), configurable via AGENT_MODEL
- **Authentication**: GitHub PAT, OAuth, or CLI token support
- **Security**: Read-only mode by default, comprehensive input validation
- **Logging**: Structured logging with security event tracking
- **Testing**: 80% coverage requirement with unit/integration tests

## Next Steps
- Complete OAuth flow testing and validation
- Enhance error handling and recovery mechanisms
- Expand GitHub MCP tool coverage (pull requests, code search)
- Add performance monitoring and metrics collection
- Implement additional MCP server integrations
