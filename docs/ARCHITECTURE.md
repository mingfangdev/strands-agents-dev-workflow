# 🏗️ Code Assistant - Architecture Documentation

**Version**: 0.1.0  
**Framework**: Strands Agents SDK + AWS Bedrock  
**Last Updated**: 2025-08-28

## 📚 Table of Contents

- [System Overview](#-system-overview)
- [Architecture Patterns](#-architecture-patterns)
- [Component Architecture](#-component-architecture)
- [Security Architecture](#-security-architecture)
- [Data Flow](#-data-flow)
- [Integration Architecture](#-integration-architecture)
- [Performance Architecture](#-performance-architecture)
- [Deployment Architecture](#-deployment-architecture)

---

## 🎯 System Overview

### High-Level Architecture

The Code Assistant is built as a production-ready AI agent leveraging modern architectural patterns for security, scalability, and maintainability.

```
┌─────────────────────────────────────────────────────────────┐
│                    Code Assistant Agent                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │    User     │  │    CLI      │  │  Interactive Mode   │  │
│  │ Interface   │  │  Interface  │  │    (Terminal)       │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                    Agent Core Layer                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Request   │  │   Agent     │  │     Code           │  │
│  │ Processor   │  │  Factory    │  │   Assistant        │  │
│  │             │  │             │  │    Agent           │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│                    Service Layer                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   GitHub    │  │    Jira     │  │     File           │  │
│  │  Service    │  │   Service   │  │   Operations       │  │
│  │             │  │             │  │                    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│                 Authentication Layer                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Token     │  │   OAuth     │  │    Secure          │  │
│  │  Resolver   │  │   Flows     │  │   Storage          │  │
│  │             │  │             │  │                    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│                   Infrastructure Layer                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Strands   │  │    AWS      │  │     MCP            │  │
│  │    SDK      │  │  Bedrock    │  │   Servers          │  │
│  │             │  │             │  │                    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Core Design Principles

#### Security-First Design
- **Defense in Depth**: Multiple layers of security validation
- **Zero Trust**: All inputs validated, all operations audited
- **Least Privilege**: Minimal required permissions and access
- **Secure by Default**: Safe configuration out of the box

#### Modular Architecture
- **Separation of Concerns**: Clear responsibility boundaries
- **Dependency Injection**: Configurable component relationships
- **Interface Segregation**: Minimal, focused interfaces
- **Plugin Architecture**: Extensible tool and service integration

#### Production Readiness
- **Error Resilience**: Comprehensive error handling and recovery
- **Observability**: Structured logging and health monitoring
- **Scalability**: Async operations and resource management
- **Maintainability**: Clean code patterns and documentation

---

## 🔧 Architecture Patterns

### Primary Architectural Patterns

#### 1. Factory Pattern
**Implementation**: `AgentFactory` for dependency injection and configuration

```python
class AgentFactory:
    def __init__(self, settings: Settings | None = None, 
                 service: GitHubService | None = None,
                 token_resolver: TokenResolver | None = None):
        """Factory with dependency injection"""
    
    async def build(self, model: str | None = None) -> Agent:
        """Create fully configured agent instance"""
```

**Benefits**:
- Centralized configuration management
- Testable component creation
- Runtime dependency resolution
- Configuration flexibility

#### 2. Strategy Pattern
**Implementation**: Multi-method authentication with fallback chain

```python
class TokenResolver:
    async def get_github_token(self) -> str | None:
        """Strategy pattern for token resolution"""
        strategies = [
            self._get_cached_token,      # Fast cached lookup
            self._get_oauth_token,       # Secure OAuth token
            self._get_pat_token,         # Environment PAT
            self._get_gh_cli_token       # GitHub CLI fallback
        ]
        
        for strategy in strategies:
            if token := await strategy():
                return token
        return None
```

**Benefits**:
- Flexible authentication methods
- Graceful fallback handling
- Easy addition of new strategies
- Independent strategy testing

#### 3. Template Method Pattern
**Implementation**: OAuth flows with platform-specific implementations

```python
class BaseOAuthFlow:
    async def execute_flow(self) -> OAuthToken:
        """Template method defining OAuth process"""
        auth_url = await self.build_auth_url()
        code = await self.get_authorization_code()
        token = await self.exchange_code_for_token(code)
        await self.store_token(token)
        return token
    
    # Abstract methods for platform-specific implementation
    async def build_auth_url(self) -> str: ...
    async def get_authorization_code(self) -> str: ...
```

#### 4. Observer Pattern
**Implementation**: Health monitoring and event logging

```python
class HealthChecker:
    def __init__(self):
        self.observers = []
    
    def add_observer(self, observer: HealthObserver):
        self.observers.append(observer)
    
    async def check_component(self, component: str) -> dict:
        result = await self._perform_check(component)
        for observer in self.observers:
            await observer.on_health_event(component, result)
        return result
```

#### 5. MVC (Model-View-Controller)
**Implementation**: Separation of agent logic, tools, and interfaces

```
Model (Data Layer)
├── Settings (Configuration data)
├── OAuthToken (Authentication data)
└── FileMetadata (File system data)

View (Presentation Layer)  
├── CLI Interface (Terminal output)
├── Interactive Mode (Colored prompts)
└── JSON Output (Machine-readable)

Controller (Logic Layer)
├── CodeAssistantAgent (Main orchestration)
├── RequestProcessor (Request handling)
└── Tool Dispatching (Operation routing)
```

---

## 🏛️ Component Architecture

### Layer 1: User Interface Components

#### CLI Interface
**Location**: `scripts/run_agent.py`
**Responsibilities**:
- Command-line argument parsing
- Environment validation coordination
- Output formatting (JSON/text)
- Error presentation

```python
# Architecture pattern: Command Pattern
async def main():
    parser = setup_argument_parser()
    args = parser.parse_args()
    
    # Command routing
    if args.health_check:
        await run_health_check(agent, args.json)
    elif args.interactive:
        await interactive_mode(agent)
    # ... other commands
```

#### Interactive Mode
**Responsibilities**:
- Real-time user interaction
- Colored terminal output
- Command history and completion
- Session management

### Layer 2: Agent Core Components

#### CodeAssistantAgent
**Location**: `src/agent/code_agent.py`
**Responsibilities**:
- Main agent orchestration
- Strands SDK integration
- Tool aggregation and dispatch
- High-level operation coordination

```python
class CodeAssistantAgent:
    def __init__(self, model: str | None = None):
        # Dependency injection through factory
        self._factory = AgentFactory()
        self._strands_agent = None
        self.model = model
    
    async def get_agent(self) -> Agent:
        """Lazy initialization with caching"""
        if self._strands_agent is None:
            self._strands_agent = await self._factory.build(self.model)
        return self._strands_agent
```

#### RequestProcessor
**Location**: `src/agent/request_processor.py`
**Responsibilities**:
- Request lifecycle management
- Error handling and recovery
- Output capture and formatting
- Agent session management

#### AgentFactory
**Location**: `src/agent/agent_factory.py`
**Responsibilities**:
- Component dependency injection
- Configuration management
- Service initialization
- Tool registration

### Layer 3: Service Components

#### GitHubService
**Location**: `src/agent/github_service.py`
**Responsibilities**:
- High-level GitHub operations
- MCP client orchestration
- Tool aggregation
- Error translation

```python
class GitHubService:
    def __init__(self, client: GitHubMCPClient | None = None):
        self.client = client or GitHubMCPClient()
    
    async def list_repositories(self, username: str, **kwargs) -> dict[str, Any]:
        """Business logic layer over MCP tools"""
        return await self.client.call_tool("list_repositories", {
            "username": username,
            **kwargs
        })
```

#### JiraService
**Location**: `src/agent/jira_service.py`
**Responsibilities**:
- Jira API integration
- Issue management operations
- Project and workflow handling
- OAuth token coordination

### Layer 4: Authentication Components

#### TokenResolver
**Location**: `src/auth/token_resolver.py`
**Architecture Pattern**: Strategy + Chain of Responsibility

```python
class TokenResolver:
    def __init__(self):
        self.storage = SecureTokenStorage()
        self._token_cache = {}
        self._cache_expiry = {}
    
    async def get_github_token(self) -> str | None:
        """Multi-strategy token resolution with caching"""
        # Check cache first (performance optimization)
        if self._is_cached_token_valid():
            return self._token_cache.get("github")
        
        # Strategy chain with fallback
        for strategy in self._get_token_strategies():
            if token := await strategy():
                self._cache_token(token)
                return token
        
        return None
```

#### OAuth Flow Components
**Locations**: `src/auth/flows/`
**Pattern**: Template Method + State Machine

```python
# State machine for OAuth flows
class OAuthState(Enum):
    INITIAL = "initial"
    AUTH_URL_GENERATED = "auth_url_generated"
    USER_AUTHORIZING = "user_authorizing"
    CODE_RECEIVED = "code_received"
    TOKEN_EXCHANGED = "token_exchanged"
    COMPLETED = "completed"
    ERROR = "error"
```

#### SecureStorage
**Location**: `src/auth/secure_storage.py`
**Pattern**: Adapter + Platform Strategy

```python
class SecureTokenStorage:
    def __init__(self, fallback_to_file: bool = True):
        self.backend = self._select_backend()
        self.fallback_enabled = fallback_to_file
    
    def _select_backend(self) -> StorageBackend:
        """Platform detection and adapter selection"""
        if platform.system() == "Darwin":
            return KeychainStorageBackend()
        elif platform.system() == "Windows":
            return CredentialStoreBackend()
        elif platform.system() == "Linux":
            return SecretServiceBackend()
        else:
            return EncryptedFileBackend()
```

### Layer 5: Tool Components

#### File Tools
**Location**: `src/agent/tools/file_tools.py`
**Pattern**: Command + Validation Pipeline

```python
@tool
def read_file(path: str) -> str:
    """Secure file reading with validation pipeline"""
    # Validation pipeline
    validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)
    validate_file_size(path, Settings.MAX_FILE_SIZE)
    validate_permissions(path, "read")
    
    # Audit logging
    log_file_operation("read", path, True)
    
    # Safe execution
    return _safe_file_read(path)
```

#### MCP Integration
**Location**: `src/agent/github_mcp_client.py`
**Pattern**: Proxy + Connection Pool

```python
class GitHubMCPClient:
    def __init__(self):
        self._client: MCPClient | None = None
        self._tools: list[Any] | None = None
        self._connection_pool = ConnectionPool(max_size=5)
    
    async def ensure_connection(self) -> tuple[MCPClient, list[Any]]:
        """Connection pooling with lazy initialization"""
        if self._client is None:
            self._client = await self._connection_pool.get_connection()
            self._tools = await self._client.list_tools()
        return self._client, self._tools
```

---

## 🔒 Security Architecture

### Multi-Layer Security Model

#### Layer 1: Input Validation
**Location**: Throughout application, centralized in `src/utils/error_handler.py`

```python
def validate_file_path(file_path: str, allowed_extensions: list | None = None) -> None:
    """Comprehensive path validation"""
    # Normalize and resolve path
    normalized = Path(file_path).resolve()
    
    # Prevent path traversal
    if ".." in file_path or str(normalized).startswith("/"):
        raise SecurityError("Path traversal attempt detected")
    
    # Extension validation
    if allowed_extensions and normalized.suffix not in allowed_extensions:
        raise ValidationError(f"File extension {normalized.suffix} not allowed")
    
    # Additional security checks
    validate_path_length(str(normalized))
    validate_no_special_chars(str(normalized))
```

#### Layer 2: Authentication Security
**Multi-Method Authentication Chain**:

```python
# Priority-ordered authentication methods
Authentication Strategy Priority:
1. OAuth Token (highest security)
   ├── PKCE for browser flows
   ├── Device flow for headless environments
   └── Secure keychain storage
   
2. Personal Access Token
   ├── Environment variable storage
   ├── Scope validation
   └── Token rotation support
   
3. GitHub CLI Token (fallback)
   ├── Local credential extraction
   ├── Validation against GitHub API
   └── Limited scope awareness
```

#### Layer 3: Transport Security
- **HTTPS Only**: All external API communications encrypted
- **Certificate Validation**: SSL/TLS certificate verification enabled
- **Token Transmission**: Secure headers, no URL parameters
- **Request Signing**: OAuth signature verification where applicable

#### Layer 4: Data Protection
**Secure Storage Architecture**:

```python
# Platform-specific secure storage
Storage Backend Selection:
├── macOS: Keychain Services
│   ├── Keychain integration via Security framework
│   ├── Access control with SecAccessControl
│   └── Biometric protection support
│
├── Windows: Credential Manager
│   ├── Windows Credential Store integration
│   ├── User-specific credential isolation
│   └── System-level encryption
│
├── Linux: Secret Service
│   ├── D-Bus Secret Service API
│   ├── gnome-keyring or KWallet backends
│   └── Session-based unlocking
│
└── Fallback: Encrypted File Storage
    ├── AES-256 encryption with Fernet
    ├── User password-derived keys
    └── Secure file permissions (600)
```

#### Layer 5: Audit and Monitoring
**Security Event Logging**:

```python
# Structured security logging
SecurityEventTypes:
├── Authentication Events
│   ├── Token validation attempts
│   ├── OAuth flow completions
│   └── Authentication failures
│
├── Authorization Events
│   ├── Permission checks
│   ├── Scope validations
│   └── Access denials
│
├── Data Access Events
│   ├── File operations (read/write/delete)
│   ├── Repository access
│   └── API calls with sensitive data
│
└── Security Violations
    ├── Path traversal attempts
    ├── Invalid token usage
    └── Rate limit exceeded events
```

---

## 🔄 Data Flow

### Request Processing Flow

```mermaid
graph TD
    A[User Input] --> B[CLI Interface]
    B --> C[Argument Parser]
    C --> D[Environment Validator]
    D --> E[Request Processor]
    E --> F[Agent Factory]
    F --> G[Code Assistant Agent]
    G --> H[Strands Agent]
    H --> I[Tool Dispatcher]
    I --> J{Tool Type}
    
    J -->|File Op| K[File Tools]
    J -->|GitHub| L[GitHub Service]
    J -->|Jira| M[Jira Service]
    
    K --> N[File System]
    L --> O[GitHub MCP Client]
    M --> P[Jira API Client]
    
    O --> Q[GitHub API]
    P --> R[Jira API]
    
    N --> S[Response Aggregator]
    Q --> S
    R --> S
    
    S --> T[Response Formatter]
    T --> U[User Output]
```

### Authentication Flow

```mermaid
graph TD
    A[Authentication Request] --> B[Token Resolver]
    B --> C{Cached Token Valid?}
    
    C -->|Yes| D[Return Cached Token]
    C -->|No| E[OAuth Token Available?]
    
    E -->|Yes| F[Secure Storage]
    F --> G{Token Valid?}
    G -->|Yes| H[Cache & Return]
    G -->|No| I[Refresh Token]
    
    E -->|No| J[PAT Available?]
    J -->|Yes| K[Environment Variables]
    K --> L[Validate PAT]
    
    J -->|No| M[GitHub CLI Token?]
    M -->|Yes| N[Extract CLI Token]
    N --> O[Validate CLI Token]
    
    M -->|No| P[Authentication Failed]
    
    I --> Q{Refresh Success?}
    Q -->|Yes| H
    Q -->|No| R[Start OAuth Flow]
    
    R --> S[OAuth Provider]
    S --> T[User Authorization]
    T --> U[Authorization Code]
    U --> V[Token Exchange]
    V --> W[Store Token]
    W --> H
```

### File Operation Flow

```mermaid
graph TD
    A[File Operation Request] --> B[Path Validation]
    B --> C{Path Safe?}
    
    C -->|No| D[Security Error]
    C -->|Yes| E[Extension Check]
    
    E --> F{Extension Allowed?}
    F -->|No| G[Validation Error]
    F -->|Yes| H[Permission Check]
    
    H --> I{Has Permission?}
    I -->|No| J[Permission Error]
    I -->|Yes| K[Size Check]
    
    K --> L{Size OK?}
    L -->|No| M[Size Error]
    L -->|Yes| N[Execute Operation]
    
    N --> O[Audit Log]
    O --> P[Return Result]
    
    D --> Q[Error Handler]
    G --> Q
    J --> Q
    M --> Q
    Q --> R[Error Response]
```

---

## 🔌 Integration Architecture

### External Service Integration

#### AWS Bedrock Integration
**Pattern**: Adapter + Connection Pool

```python
# Strands SDK handles Bedrock integration
class StrandsBedrockAdapter:
    def __init__(self, model: str, region: str):
        self.model = model
        self.region = region
        self._client_pool = BedrockClientPool()
    
    async def invoke_model(self, prompt: str) -> str:
        client = await self._client_pool.get_client()
        response = await client.invoke_model(
            modelId=self.model,
            body=self._format_prompt(prompt)
        )
        return self._parse_response(response)
```

#### GitHub MCP Integration
**Pattern**: Proxy + Event-Driven

```python
# MCP Server Communication
MCP Protocol Flow:
1. Client Discovery
   ├── Connect to MCP server endpoint
   ├── Retrieve available tools
   └── Build tool registry

2. Tool Invocation
   ├── Validate parameters
   ├── Send JSON-RPC request
   ├── Handle async responses
   └── Process results

3. Error Handling
   ├── Connection failures
   ├── Tool execution errors
   └── Graceful degradation
```

#### Platform Service Integration
**Pattern**: Strategy + Adapter

```python
# Multi-platform secure storage
class PlatformStorageStrategy:
    @staticmethod
    def get_storage_adapter() -> StorageAdapter:
        platform = platform.system()
        
        adapters = {
            "Darwin": KeychainAdapter,
            "Windows": CredentialStoreAdapter,
            "Linux": SecretServiceAdapter
        }
        
        adapter_class = adapters.get(platform, EncryptedFileAdapter)
        return adapter_class()
```

### Internal Component Integration

#### Dependency Injection Container
**Pattern**: Service Locator + Factory

```python
class DIContainer:
    def __init__(self):
        self._services = {}
        self._singletons = {}
    
    def register(self, interface: Type, implementation: Type, singleton: bool = False):
        self._services[interface] = (implementation, singleton)
    
    def resolve(self, interface: Type):
        if interface in self._singletons:
            return self._singletons[interface]
        
        implementation, is_singleton = self._services[interface]
        instance = implementation()
        
        if is_singleton:
            self._singletons[interface] = instance
        
        return instance
```

#### Event-Driven Communication
**Pattern**: Observer + Event Bus

```python
class EventBus:
    def __init__(self):
        self._handlers = defaultdict(list)
    
    def subscribe(self, event_type: str, handler: Callable):
        self._handlers[event_type].append(handler)
    
    async def publish(self, event: Event):
        for handler in self._handlers[event.type]:
            await handler(event)

# Event types
Events:
├── AuthenticationEvents
│   ├── TokenRefreshed
│   ├── TokenExpired
│   └── AuthenticationFailed
│
├── FileOperationEvents
│   ├── FileRead
│   ├── FileWritten
│   └── FileDeleted
│
└── HealthEvents
    ├── ComponentHealthy
    ├── ComponentDegraded
    └── ComponentUnhealthy
```

---

## ⚡ Performance Architecture

### Asynchronous Operations

#### Async/Await Pattern
**Implementation**: Throughout application for I/O operations

```python
# Async operation coordination
class AsyncOperationCoordinator:
    async def parallel_file_operations(self, operations: list[FileOp]) -> list[Result]:
        """Execute file operations in parallel"""
        tasks = [self._execute_file_op(op) for op in operations]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return self._process_results(results)
    
    async def batch_api_calls(self, calls: list[APICall]) -> list[Response]:
        """Batch API calls with rate limiting"""
        semaphore = asyncio.Semaphore(10)  # Limit concurrent calls
        
        async def limited_call(call):
            async with semaphore:
                return await self._make_api_call(call)
        
        tasks = [limited_call(call) for call in calls]
        return await asyncio.gather(*tasks)
```

#### Connection Pooling
**Implementation**: MCP client and HTTP connection reuse

```python
class ConnectionPool:
    def __init__(self, max_size: int = 10, timeout: float = 30.0):
        self.max_size = max_size
        self.timeout = timeout
        self._pool = asyncio.Queue(maxsize=max_size)
        self._active_connections = 0
    
    async def get_connection(self) -> Connection:
        try:
            # Try to get existing connection
            connection = self._pool.get_nowait()
            if await self._validate_connection(connection):
                return connection
        except asyncio.QueueEmpty:
            pass
        
        # Create new connection if under limit
        if self._active_connections < self.max_size:
            return await self._create_connection()
        
        # Wait for available connection
        return await asyncio.wait_for(
            self._pool.get(), 
            timeout=self.timeout
        )
```

### Caching Strategy

#### Multi-Level Caching
```python
# Caching hierarchy
Caching Layers:
├── L1: In-Memory Cache (fastest)
│   ├── Token cache (5-minute TTL)
│   ├── File metadata cache
│   └── API response cache
│
├── L2: Persistent Cache (medium)
│   ├── Tool registry cache
│   ├── Configuration cache
│   └── User preference cache
│
└── L3: External Cache (slowest)
    ├── GitHub API rate limit cache
    ├── Repository metadata cache
    └── OAuth token refresh cache
```

#### Cache Implementation
```python
class MultiLevelCache:
    def __init__(self):
        self.l1_cache = {}  # In-memory
        self.l2_cache = DiskCache()  # Persistent
        self.l3_cache = RedisCache()  # External (optional)
    
    async def get(self, key: str) -> Any:
        # Check L1 cache first
        if key in self.l1_cache and not self._is_expired(key):
            return self.l1_cache[key]
        
        # Check L2 cache
        if value := await self.l2_cache.get(key):
            self.l1_cache[key] = value  # Promote to L1
            return value
        
        # Check L3 cache if available
        if self.l3_cache and (value := await self.l3_cache.get(key)):
            await self.l2_cache.set(key, value)  # Back-fill L2
            self.l1_cache[key] = value  # Promote to L1
            return value
        
        return None
```

### Resource Management

#### Memory Optimization
```python
# Memory-efficient file operations
class MemoryEfficientFileHandler:
    def __init__(self, max_file_size: int = 10 * 1024 * 1024):
        self.max_file_size = max_file_size
        self.chunk_size = 8192  # 8KB chunks
    
    async def read_large_file(self, path: str) -> AsyncIterator[str]:
        """Stream large files in chunks"""
        file_size = os.path.getsize(path)
        
        if file_size > self.max_file_size:
            raise FileOperationError(f"File too large: {file_size}")
        
        async with aiofiles.open(path, 'r') as file:
            while chunk := await file.read(self.chunk_size):
                yield chunk
```

#### Rate Limiting
```python
class RateLimiter:
    def __init__(self, max_requests: int, time_window: float):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = []
    
    async def acquire(self) -> bool:
        now = time.time()
        
        # Remove old requests outside time window
        self.requests = [req_time for req_time in self.requests 
                        if now - req_time < self.time_window]
        
        if len(self.requests) < self.max_requests:
            self.requests.append(now)
            return True
        
        # Calculate wait time
        oldest_request = min(self.requests)
        wait_time = self.time_window - (now - oldest_request)
        await asyncio.sleep(wait_time)
        
        return await self.acquire()
```

---

## 🚀 Deployment Architecture

### Container Architecture

#### Docker Configuration
**File**: `docker-compose.yml`

```yaml
# Multi-stage deployment architecture
services:
  code-assistant:
    build:
      context: .
      target: production
    environment:
      - AWS_DEFAULT_REGION=${AWS_DEFAULT_REGION}
      - GITHUB_MCP_URL=${GITHUB_MCP_URL}
    volumes:
      - ./data:/app/data:ro
      - ./logs:/app/logs
    healthcheck:
      test: ["CMD", "python", "-c", "from src.utils.health import check; check()"]
      interval: 30s
      timeout: 10s
      retries: 3
    restart: unless-stopped

  github-mcp:
    image: github-mcp-server:latest
    ports:
      - "8000:8000"
    environment:
      - GITHUB_TOKEN=${GITHUB_PAT}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 5s
      retries: 3
```

#### Multi-Stage Docker Build
```dockerfile
# Build stage
FROM python:3.12-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Production stage
FROM python:3.12-slim as production
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY src/ ./src/
COPY scripts/ ./scripts/
EXPOSE 8080
CMD ["python", "scripts/run_agent.py", "--interactive"]
```

### Environment Configuration

#### Environment Validation
**Pattern**: Configuration as Code + Validation Pipeline

```python
class EnvironmentValidator:
    def __init__(self):
        self.validators = [
            self._validate_python_version,
            self._validate_aws_credentials,
            self._validate_github_config,
            self._validate_file_permissions,
            self._validate_network_connectivity
        ]
    
    async def validate_all(self) -> ValidationReport:
        results = []
        for validator in self.validators:
            try:
                result = await validator()
                results.append(result)
            except Exception as e:
                results.append(ValidationResult(
                    name=validator.__name__,
                    status="failed",
                    error=str(e)
                ))
        
        return ValidationReport(results)
```

#### Configuration Management
```python
# Environment-specific configuration
Deployment Environments:
├── Development
│   ├── Local file storage
│   ├── Debug logging enabled
│   ├── Relaxed security settings
│   └── Mock external services
│
├── Testing
│   ├── In-memory storage
│   ├── Comprehensive logging
│   ├── Strict validation
│   └── Service mocking
│
├── Staging
│   ├── Production-like storage
│   ├── Production logging
│   ├── Full security validation
│   └── Real external services
│
└── Production
    ├── Secure storage backends
    ├── Optimized logging
    ├── Maximum security settings
    └── Full external integration
```

### Scalability Architecture

#### Horizontal Scaling
```python
# Load balancing and service discovery
class ServiceMesh:
    def __init__(self):
        self.services = ServiceRegistry()
        self.load_balancer = LoadBalancer()
        self.health_checker = HealthChecker()
    
    async def route_request(self, request: Request) -> Response:
        service_instances = await self.services.get_healthy_instances(
            request.service_name
        )
        
        selected_instance = await self.load_balancer.select_instance(
            service_instances, 
            request
        )
        
        return await selected_instance.handle_request(request)
```

#### Monitoring and Observability
```python
# Comprehensive monitoring stack
Observability Stack:
├── Metrics Collection
│   ├── Request/response times
│   ├── Error rates and types
│   ├── Resource utilization
│   └── Business metrics
│
├── Logging
│   ├── Structured JSON logs
│   ├── Correlation IDs
│   ├── Security events
│   └── Audit trails
│
├── Tracing
│   ├── Request flow tracking
│   ├── Service dependency mapping
│   ├── Performance bottlenecks
│   └── Error propagation
│
└── Alerting
    ├── SLA breach notifications
    ├── Security incident alerts
    ├── Resource exhaustion warnings
    └── Service degradation notices
```

---

## 🔄 Evolution and Extensibility

### Plugin Architecture

#### Tool Plugin System
```python
# Extensible tool registration
class ToolRegistry:
    def __init__(self):
        self._tools = {}
        self._categories = {}
    
    def register_tool(self, tool: Tool, category: str = "general"):
        """Register new tool with automatic discovery"""
        self._tools[tool.name] = tool
        self._categories.setdefault(category, []).append(tool)
        
        # Automatic validation
        self._validate_tool_interface(tool)
        
        # Integration with Strands SDK
        self._register_with_strands(tool)
    
    def discover_tools(self, package: str) -> list[Tool]:
        """Auto-discover tools from package"""
        return [
            tool for tool in pkgutil.iter_modules([package])
            if hasattr(tool, '__tool__')
        ]
```

#### Service Plugin System
```python
# Service extension points
class ServiceExtensionPoint:
    def __init__(self):
        self.pre_request_hooks = []
        self.post_request_hooks = []
        self.error_handlers = []
    
    def register_hook(self, hook_type: str, hook: Callable):
        getattr(self, f"{hook_type}_hooks").append(hook)
    
    async def execute_hooks(self, hook_type: str, context: dict):
        for hook in getattr(self, f"{hook_type}_hooks"):
            await hook(context)
```

### Future Architecture Considerations

#### Microservices Migration Path
```python
# Service decomposition strategy
Microservices Architecture:
├── Authentication Service
│   ├── OAuth flow management
│   ├── Token validation
│   └── Secure storage
│
├── File Operations Service
│   ├── File system operations
│   ├── Security validation
│   └── Audit logging
│
├── GitHub Integration Service
│   ├── GitHub API operations
│   ├── MCP server management
│   └── Rate limiting
│
├── AI Agent Service
│   ├── Strands SDK integration
│   ├── Request processing
│   └── Tool orchestration
│
└── API Gateway
    ├── Request routing
    ├── Authentication
    ├── Rate limiting
    └── Response aggregation
```

#### Event-Driven Architecture
```python
# Event sourcing and CQRS preparation
class EventStore:
    async def append_event(self, stream_id: str, event: Event):
        """Append event to stream for future event sourcing"""
        pass
    
    async def get_events(self, stream_id: str, from_version: int = 0):
        """Retrieve events for replay and audit"""
        pass

# Command Query Responsibility Segregation
class CommandHandler:
    async def handle_command(self, command: Command) -> CommandResult:
        """Handle write operations"""
        pass

class QueryHandler:
    async def handle_query(self, query: Query) -> QueryResult:
        """Handle read operations with optimized data structures"""
        pass
```

---

## 📚 Architecture Decision Records (ADRs)

### ADR-001: Strands SDK for AI Agent Framework
**Decision**: Use Strands SDK as the primary AI agent framework
**Rationale**: 
- Native AWS Bedrock integration
- Tool decoration and automatic registration
- Async support for I/O operations
- Production-ready error handling

### ADR-002: MCP for External Service Integration
**Decision**: Use Model Context Protocol for GitHub integration
**Rationale**:
- Standardized tool interface
- Language-agnostic service communication
- Built-in error handling and retry logic
- Separation of concerns between agent and services

### ADR-003: Multi-Method Authentication Strategy
**Decision**: Implement fallback chain for authentication
**Rationale**:
- User flexibility and convenience
- Graceful degradation when methods unavailable
- Security through OAuth preference
- Developer experience with CLI fallback

### ADR-004: Platform-Specific Secure Storage
**Decision**: Use native platform secure storage with encrypted fallback
**Rationale**:
- Maximum security through OS integration
- User experience through native credential management
- Portability through encrypted file fallback
- Compliance with security best practices

---

**📞 Architecture Questions?**
- Technical details: Check [API Reference](./API_REFERENCE.md) for implementation specifics
- Development patterns: See [Developer Guide](./DEVELOPER_GUIDE.md) for coding guidelines
- Security model: Review [Project Index](./PROJECT_INDEX.md) for security documentation

Built with ❤️ using modern architectural patterns and security-first design principles.