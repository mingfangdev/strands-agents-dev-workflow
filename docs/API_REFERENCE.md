# 📖 Code Assistant - API Reference

**Version**: 0.1.0  
**Framework**: Strands Agents SDK + AWS Bedrock  
**Last Updated**: 2025-08-28

## 📋 API Overview

The Code Assistant provides a comprehensive API for AI-driven file operations and GitHub integration through a modular, secure architecture.

### Core API Modules

| Module | Purpose | Key Classes | Security Level |
|--------|---------|-------------|----------------|
| **Agent Core** | Main orchestration | `CodeAssistantAgent`, `AgentFactory` | 🔒 High |
| **Authentication** | OAuth & token management | `TokenResolver`, `SecureTokenStorage` | 🔒 Critical |
| **File Operations** | Secure file handling | `FileTools`, validation functions | 🔒 High |
| **GitHub Integration** | MCP-based GitHub API | `GitHubMCPClient`, `GitHubService` | 🔒 High |
| **Configuration** | Environment management | `Settings`, validation utilities | 🔒 Medium |

---

## 🧠 Agent Core API

### `CodeAssistantAgent`
**Location**: `src/agent/code_agent.py`  
**Purpose**: Main agent orchestration and user interface

```python
class CodeAssistantAgent:
    def __init__(self, model: str | None = None)
    
    # GitHub Operations
    async def list_repositories(self, username: str, **kwargs) -> dict[str, Any]
    async def get_repository_file(self, owner: str, repo: str, path: str, **kwargs) -> dict[str, Any]  
    async def create_issue(self, owner: str, repo: str, title: str, body: str = "", **kwargs) -> dict[str, Any]
    async def search_repositories(self, query: str, **kwargs) -> dict[str, Any]
    
    # Agent Management
    async def get_agent() -> Agent
    async def process_request(self, user_input: str) -> dict[str, Any]
    async def health_check() -> dict[str, Any]

# Factory Functions
def create_code_assistant(model: str | None = None) -> CodeAssistantAgent
def quick_process(prompt: str, model: str | None = None) -> dict[str, Any]
```

**Example Usage**:
```python
# Create agent instance
agent = CodeAssistantAgent(model="anthropic.claude-3-5-sonnet-20241022-v2:0")

# Process user request
result = await agent.process_request("List files in current directory")

# GitHub operations  
repos = await agent.list_repositories("octocat")
```

### `AgentFactory`
**Location**: `src/agent/agent_factory.py`  
**Purpose**: Agent creation with dependency injection

```python
class AgentFactory:
    def __init__(self, settings: Settings | None = None, 
                 service: GitHubService | None = None,
                 token_resolver: TokenResolver | None = None)
    
    async def build(self, model: str | None = None) -> Agent
```

### `RequestProcessor`
**Location**: `src/agent/request_processor.py`  
**Purpose**: Request handling and agent lifecycle management

```python
class RequestProcessor:
    def __init__(self, factory: AgentFactory | None = None)
    
    async def ensure_agent(self, model: str | None = None) -> Agent
    async def process(self, user_input: str, model: str | None = None) -> dict[str, Any]
```

---

## 🔐 Authentication API

### `TokenResolver`
**Location**: `src/auth/token_resolver.py`  
**Purpose**: Multi-method GitHub token resolution with fallback chain

```python
class TokenResolver:
    def __init__(self)
    
    # Core token operations
    async def get_github_token(self) -> str | None
    async def refresh_token(self) -> str | None
    async def validate_token(self, token: str) -> bool
    async def get_token_info(self) -> dict
    
    # Cache management
    def clear_cache(self) -> None
    def _cache_token(self, token: str, expires_in: int = 3600) -> None
    def _is_token_valid(self) -> bool
```

**Token Resolution Priority**:
1. Valid cached OAuth token
2. Fresh OAuth token from storage  
3. Personal Access Token from environment
4. GitHub CLI token (`gh auth token`)

### `SecureTokenStorage`
**Location**: `src/auth/secure_storage.py`  
**Purpose**: Platform-aware secure credential storage

```python
class SecureTokenStorage:
    def __init__(self, fallback_to_file: bool = True)
    
    # Token operations
    def store_token(self, key: str, token: OAuthToken) -> bool
    def retrieve_token(self, key: str) -> OAuthToken | None
    def delete_token(self, key: str) -> bool
    def list_keys(self) -> list[str]
    
    # Platform detection
    def get_storage_type(self) -> str
```

**Platform Support**:
- **macOS**: Keychain Services integration
- **Windows**: Credential Manager integration  
- **Linux**: Secret Service (libsecret) integration
- **Fallback**: Encrypted file storage with cryptography

### OAuth Flow Classes

#### `GitHubOAuthFlow`
**Location**: `src/auth/flows/github_flow.py`

```python
class GitHubOAuthFlow:
    # Browser flow (PKCE)
    def start_browser_flow(self) -> tuple[str, dict]
    def complete_browser_flow(self, code: str, state: str, stored_state: dict) -> OAuthToken
    
    # Device flow  
    def start_device_flow(self) -> dict
    def poll_device_flow(self, device_code: str, interval: int) -> OAuthToken
```

---

## 📁 File Operations API

### `FileTools` Class
**Location**: `src/agent/tools/file_tools.py`  
**Purpose**: Secure file operations with validation and logging

```python
# Tool Functions (Strands SDK decorated)
@tool
def read_file(path: str) -> str
    """Read file with security validation and size limits"""

@tool  
def write_file(path: str, content: str, append: bool = False) -> str
    """Write file with path validation and permission checks"""

@tool
def list_files(directory_path: str = ".", pattern: str = "*", recursive: bool = False) -> list[dict[str, Any]]
    """List files with metadata and security filtering"""

@tool
def delete_file(path: str) -> str
    """Delete file with validation and audit logging"""

@tool
def file_exists(path: str) -> bool
    """Check file existence with path validation"""

@tool  
def get_file_info(path: str) -> dict[str, Any]
    """Get detailed file metadata and permissions"""
```

### Playground Tools
**Location**: `src/agent/tools/file_tools.py`  
**Purpose**: Temporary code testing environment

```python
@tool
def playground_create_session(session_name: str | None = None) -> str

@tool
def playground_clone_repo(repo_url: str, session_name: str | None = None, target_dir: str | None = None) -> str

@tool
def playground_run_command(command: str, session_name: str | None = None, working_dir: str | None = None) -> dict

@tool
def playground_install_deps(session_name: str | None = None, working_dir: str | None = None, package_manager: str = "auto") -> dict
```

### Security Validation Functions
```python
def validate_file_path(file_path: str, allowed_extensions: list | None = None) -> None
    """Validates file paths for security (path traversal, extensions)"""

def validate_github_params(owner: str, repo: str) -> None  
    """Validates GitHub API parameters for security"""
```

---

## 🐙 GitHub Integration API

### `GitHubMCPClient`
**Location**: `src/agent/github_mcp_client.py`  
**Purpose**: MCP-based GitHub API integration

```python
class GitHubMCPClient:
    def __init__(self, settings: Settings | None = None, token_resolver: TokenResolver | None = None)
    
    # Connection management
    async def ensure_connection(self) -> tuple[MCPClient, list[Any]]
    async def close(self) -> None
    
    # Tool management
    async def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> Any
    async def list_tools(self) -> list[Any] 
    async def all_tools(self) -> list[Any]
    async def aggregated_file_tools(self) -> list[TypingCallable[..., Any]]
```

### `GitHubService`
**Location**: `src/agent/github_service.py`  
**Purpose**: High-level GitHub operations

```python
class GitHubService:
    # Repository operations
    async def list_repositories(self, username: str, **kwargs) -> dict[str, Any]
    async def get_repository_file(self, owner: str, repo: str, path: str, **kwargs) -> dict[str, Any]
    async def search_repositories(self, query: str, **kwargs) -> dict[str, Any]
    
    # Issue operations
    async def create_issue(self, owner: str, repo: str, title: str, body: str = "", **kwargs) -> dict[str, Any]
    
    # Tool management
    async def tools(self) -> list[Any]
```

---

## ⚙️ Configuration API

### `Settings`
**Location**: `src/config/settings.py`  
**Purpose**: Environment-based configuration management

```python
class Settings:
    # AWS Configuration
    AWS_DEFAULT_REGION: str
    AWS_ACCESS_KEY_ID: str | None
    AWS_SECRET_ACCESS_KEY: str | None
    AWS_SESSION_TOKEN: str | None
    
    # Model Configuration
    BEDROCK_MODEL_ID: str
    AGENT_MODEL: str
    
    # GitHub Configuration  
    GITHUB_PAT: str | None
    GITHUB_MCP_URL: str
    GITHUB_TOOLSETS: str
    GITHUB_READ_ONLY: bool
    
    # File Operations
    MAX_FILE_SIZE: int
    ALLOWED_FILE_EXTENSIONS: list
    
    # Class methods
    @classmethod
    def validate(cls) -> bool
    
    @classmethod
    def to_dict(cls) -> dict
    
    @classmethod
    def get_github_headers(cls, oauth_token: str | None = None) -> dict
```

---

## 🛡️ Error Handling API

### Exception Hierarchy
**Location**: `src/utils/error_handler.py`

```python
class CodeAgentError(Exception):
    def __init__(self, message: str, error_code: str | None = None, details: dict[str, Any] | None = None)
    def to_dict(self) -> dict[str, Any]

class FileOperationError(CodeAgentError):
    def __init__(self, message: str, file_path: str | None = None, operation: str | None = None)

class GitHubAPIError(CodeAgentError):
    def __init__(self, message: str, status_code: int | None = None, url: str | None = None)

class AuthenticationError(CodeAgentError):
    def __init__(self, message: str, auth_type: str | None = None)

class ValidationError(CodeAgentError):
    def __init__(self, message: str, field: str | None = None, value: Any = None)

class SecurityError(CodeAgentError):
    def __init__(self, message: str, security_issue: str | None = None)
```

### Error Handling Functions

```python
def handle_error(error: Exception, context: str | None = None) -> dict[str, Any]
    """Centralized error handling with structured logging"""

@safe_execute  
def safe_operation():
    """Decorator for safe function execution with error handling"""

@retry_on_failure(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0)
def resilient_operation():
    """Decorator for retry logic with exponential backoff"""
```

---

## 📊 Logging & Health API

### `HealthChecker`
**Location**: `src/agent/health.py`

```python
class HealthChecker:
    def __init__(self)
    
    async def check(self) -> dict[str, Any]
    # Returns: {"status": "healthy|degraded|unhealthy", "checks": {...}, "timestamp": "..."}
```

### Logging Functions
**Location**: `src/utils/logger.py`

```python
def get_logger(name: str) -> Logger
    """Get configured logger instance"""

def log_file_operation(operation: str, path: str, success: bool, size: int | None = None) -> None
    """Log file operations for audit trail"""

def log_security_event(event_type: str, description: str, severity: str = "INFO") -> None
    """Log security events with structured data"""
```

---

## 🎯 Usage Examples

### Basic Agent Usage
```python
from src.agent.code_agent import create_code_assistant

# Create agent
agent = create_code_assistant()

# Process user request
result = await agent.process_request("List Python files in src directory")
print(result)
```

### File Operations
```python
from src.agent.tools.file_tools import FileTools

tools = FileTools()

# Read file
content = tools.read_file("src/config/settings.py")

# Write file
tools.write_file("output.txt", "Hello World")

# List files with pattern
files = tools.list_files("src", pattern="*.py", recursive=True)
```

### Authentication
```python
from src.auth.token_resolver import TokenResolver

resolver = TokenResolver()

# Get GitHub token (tries multiple methods)
token = await resolver.get_github_token()

# Validate token
is_valid = await resolver.validate_token(token)

# Get token info
info = await resolver.get_token_info()
```

### GitHub Operations
```python
from src.agent.github_service import GitHubService

service = GitHubService()

# List repositories
repos = await service.list_repositories("octocat")

# Get file content
file_content = await service.get_repository_file("microsoft", "vscode", "README.md")

# Search repositories
results = await service.search_repositories("language:python machine learning")
```

---

## 🔗 API Integration Points

### External APIs
- **AWS Bedrock**: Claude model access via Strands SDK
- **GitHub API v4**: Repository and issue management via MCP
- **OAuth 2.0**: GitHub and Atlassian authentication endpoints

### Internal Integration
```
Request → RequestProcessor → Agent → Tools → External APIs
   ↓           ↓              ↓       ↓         ↓
Validation → Factory → MCP Client → Auth → Response
```

### Tool Registration
```python
# Tools are auto-discovered by Strands SDK via @tool decorator
@tool
def custom_operation(param: str) -> str:
    """Custom tool with automatic registration"""
    return f"Processed: {param}"
```

---

## 📈 Performance Considerations

### Async Operations
- All external API calls use `async/await`
- Connection pooling for MCP clients
- Token caching with expiration management

### Resource Management  
- File size limits (10MB default)
- Request timeout handling
- Memory-efficient file operations
- Connection lifecycle management

### Error Resilience
- Retry logic with exponential backoff
- Graceful degradation for optional services
- Comprehensive error logging and reporting

---

## 🔒 Security Best Practices

### API Security
- Input validation on all parameters
- Path traversal protection for file operations
- Token validation and secure storage
- Audit logging for security events

### Authentication Security
- OAuth 2.0 with PKCE for browser flows
- Secure token storage in system keychains
- Token refresh and expiration handling
- Multiple fallback authentication methods

### Data Protection
- No secrets in logs or error messages
- Secure credential handling throughout API
- Platform-specific secure storage implementations
- Encrypted fallback storage option

---

**📞 Support**: For API questions, check [CLAUDE.md](../CLAUDE.md) for project-specific guidance and implementation patterns.