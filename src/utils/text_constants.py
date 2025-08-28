"""Text constants and templates for the Code Assistant application.

This module centralizes all user-facing text to improve maintainability,
consistency, and future internationalization support.
"""

import textwrap
from typing import Any


class AppConstants:
    """Core application constants."""

    APP_NAME = "Code Assistant"
    APP_DESCRIPTION = "AI assistant for file operations and GitHub integration"


class Icons:
    """Emoji icons used throughout the application."""

    # Status icons
    SUCCESS = "✅"
    ERROR = "❌"
    INFO = "ℹ️"
    WARNING = "⚠️"

    # Activity icons
    ROBOT = "🤖"
    HEALTH = "🏥"
    SEARCH = "🔍"
    TOOLS = "📚"
    LIGHTBULB = "💡"
    BOOK = "📖"
    THINKING = "🤔"
    WAVE = "👋"


class Messages:
    """User-facing messages organized by category."""

    # Welcome and goodbye messages
    WELCOME_INTERACTIVE = f"{Icons.ROBOT} Code Assistant - Interactive Mode"
    GOODBYE = f"Goodbye! {Icons.WAVE}"
    PROCESSING = f"{Icons.THINKING} Processing..."

    # Operation start messages
    HEALTH_CHECK_START = f"{Icons.HEALTH} Running Health Check..."
    CONFIG_VALIDATION_START = f"{Icons.SEARCH} Validating Configuration..."

    # Status messages
    OPERATION_SUCCESS = "Operation completed successfully"
    CONFIG_VALIDATION_COMPLETE = f"{Icons.SUCCESS} Configuration validation complete"

    # Error messages
    INTERRUPTED = "Operation interrupted by user."
    UNKNOWN_ERROR = "Unknown error"
    FATAL_ERROR_TEMPLATE = "Fatal error: {error}"
    TOKEN_INVALID = f"{Icons.ERROR} GitHub token invalid or missing"
    TOKEN_VALIDATION_FAILED = f"{Icons.ERROR} Token validation failed: {{error}}"

    # Interactive mode messages
    INTERACTIVE_INSTRUCTIONS = "Type 'help' for available commands, 'quit' to exit"
    INTERACTIVE_SEPARATOR = "-" * 50
    NO_OPERATION_SPECIFIED = "No operation specified. Entering interactive mode..."
    USE_HELP_FOR_OPTIONS = "Use --help to see available options."


class ArgumentHelp:
    """Help text for command line arguments."""

    # Operation modes
    INTERACTIVE = "Run in interactive mode"
    PROMPT = "Process a single prompt and exit"
    HEALTH_CHECK = "Run health check on all systems"
    VALIDATE = "Validate configuration and tokens"

    # Configuration options
    MODEL = "AI model to use (default: from settings)"

    # Output options
    JSON = "Output results in JSON format"
    VERBOSE = "Enable verbose logging"
    DEBUG = "Enable debug logging"
    LOG_FILE = "Log to file (in addition to console)"


class Templates:
    """Multi-line text templates."""

    CLI_HELP = textwrap.dedent("""
        Examples:
          python run_agent.py --interactive
          python run_agent.py --prompt "List all Python files in the current directory"
          python run_agent.py --health-check
          python run_agent.py --validate
    """).strip()

    INTERACTIVE_HELP = textwrap.dedent(f"""
        {Icons.BOOK} Available Commands:
          help     - Show this help
          health   - Run health check
          tools    - List available tools
          validate - Validate configuration
          quit     - Exit the agent

        {Icons.LIGHTBULB} Examples:
          > Read the file src/config/settings.py
          > List repositories for user 'octocat'
          > Get README.md from microsoft/vscode
          > Create issue 'Bug Report' in myorg/myrepo
    """).strip()

    CONFIG_STATUS = textwrap.dedent("""
        {success_icon} Agent model: {agent_model}
        {success_icon} GitHub MCP URL: {github_url}
        {success_icon} Read-only mode: {read_only}
    """).strip()


class StatusText:
    """Status-related text constants."""

    OK = "OK"
    FAIL = "FAIL"
    HEALTHY = f"{Icons.SUCCESS} HEALTHY"
    UNHEALTHY = f"{Icons.ERROR} UNHEALTHY"
    METADATA_HEADER = "\nMetadata:"


class LogMessages:
    """Logging message templates for consistent log formatting."""

    # Agent initialization
    AGENT_INITIALIZED = "Code Assistant Agent initialized with model: {model}"
    STRANDS_NOT_AVAILABLE = "Strands not available, using stub implementation"
    AGENT_INITIALIZING = "Initializing Code Assistant Agent..."

    # GitHub MCP connection
    CONNECTING_GITHUB_MCP = "Connecting to GitHub MCP at {url}"
    GITHUB_MCP_CONNECTED = "Connected to GitHub MCP server"
    GITHUB_MCP_TOOLS_RETRIEVED = "Retrieved {count} GitHub MCP tools"
    GITHUB_MCP_CONNECTION_CLOSED = "GitHub MCP connection closed"
    GITHUB_MCP_CONNECTION_FAILED = "Failed to connect to GitHub MCP: {error}"
    GITHUB_TOOLS_RETRIEVAL_FAILED = "Could not retrieve GitHub tools: {error}"

    # Tool execution
    CALLING_GITHUB_TOOL = "Calling GitHub tool: {tool_name} with args: {args}"
    GITHUB_TOOL_COMPLETED = "GitHub tool {tool_name} completed successfully"
    GITHUB_TOOL_FAILED = "GitHub tool {tool_name} failed: {error}"

    # Request processing
    PROCESSING_REQUEST = "Processing request: {request_preview}..."
    REQUEST_PROCESSED = "Request processed successfully"
    REQUEST_PROCESSING_FAILED = "Request processing failed: {error}"
    PROCESSING_SINGLE_PROMPT = "Processing single prompt..."

    # Health checks
    FILE_TOOLS_HEALTH_CHECK_FAILED = "File tools health check failed: {error}"
    GITHUB_MCP_HEALTH_CHECK_FAILED = "GitHub MCP health check failed: {error}"

    # Token management
    TOKEN_RESOLVER_INITIALIZED = "Token resolver initialized"
    USING_CACHED_OAUTH_TOKEN = "Using cached OAuth token"
    OAUTH_TOKEN_RETRIEVED = "Retrieved OAuth token from storage"
    USING_PERSONAL_ACCESS_TOKEN = "Using Personal Access Token"
    NO_GITHUB_AUTH_AVAILABLE = "No GitHub authentication available"
    TOKEN_RESOLUTION_FAILED = "Token resolution failed: {error}"
    OAUTH_TOKEN_RETRIEVAL_FAILED = "OAuth token retrieval failed: {error}"
    TOKEN_CACHED = "Token cached successfully"
    FORCING_TOKEN_REFRESH = "Forcing token refresh"
    TOKEN_CACHE_CLEARED = "Token cache cleared"
    TOKEN_VALIDATION_FAILED = "Token validation failed: {error}"

    # Token manager
    TOKEN_STORED_AND_MONITOR_STARTED = (
        "Token stored and refresh monitor started for user: {user_id}"
    )
    NO_TOKEN_FOUND = "No token found for user: {user_id}"
    TOKEN_NEEDS_REFRESH = "Token needs refresh, attempting refresh..."
    TOKEN_REFRESHED_SUCCESSFULLY = "Token refreshed successfully"
    TOKEN_REFRESH_FAILED = "Token refresh failed"
    NO_REFRESH_TOKEN_AVAILABLE = "No refresh token available"
    TOKEN_REFRESH_MONITOR_STARTED = "Token refresh monitor started"
    BACKGROUND_TOKEN_REFRESH_TRIGGERED = "Background token refresh triggered"
    BACKGROUND_TOKEN_REFRESH_COMPLETED = "Background token refresh completed"
    BACKGROUND_TOKEN_REFRESH_FAILED = "Background token refresh failed"
    TOKEN_REFRESH_MONITOR_ERROR = "Error in token refresh monitor: {error}"
    TOKEN_REVOCATION_FAILED = "Token revocation failed: {error}"
    TOKEN_REVOKED_AND_DELETED = "Token revoked and deleted for user: {user_id}"

    # Error handling
    INTERACTIVE_MODE_ERROR = "Interactive mode error: {error}"
    FATAL_ERROR = "Fatal error: {error}"
    SECURITY_ERROR = "Security error in {context}: {error}"
    AUTHENTICATION_ERROR = "Authentication error in {context}: {error}"
    CODE_AGENT_ERROR = "Code Agent error in {context}: {error}"
    UNEXPECTED_ERROR = "Unexpected error in {context}: {error}"


class ErrorMessages:
    """Error message constants for exceptions and error handling."""

    # Agent errors
    NO_GITHUB_TOKEN_AVAILABLE = "No GitHub token available"
    GITHUB_MCP_CONNECTION_ERROR = "Failed to connect to GitHub MCP: {error}"
    GITHUB_TOOL_EXECUTION_ERROR = "GitHub tool {tool_name} failed: {error}"

    # File operation errors
    FILE_PATH_EMPTY = "File path cannot be empty"
    INVALID_FILE_PATH = "Invalid file path: {path}"
    FILE_NOT_FOUND = "File not found: {path}"
    PERMISSION_DENIED = "Permission denied: {path}"

    # Validation errors
    VALIDATION_FAILED = "Validation failed: {details}"
    INVALID_INPUT = "Invalid input: {input}"
    MISSING_REQUIRED_FIELD = "Missing required field: {field}"


class AuthFlowMessages:
    """Messages for authentication flows."""

    # GitHub OAuth flow
    GITHUB_OAUTH_REQUIRED = f"\n{Icons.SEARCH} GitHub OAuth Authentication Required"
    OPENING_BROWSER = "Opening browser for authorization..."
    BROWSER_FALLBACK = "If the browser doesn't open, visit: {url}"
    WAITING_FOR_AUTH = "Waiting for authorization (timeout: {timeout} seconds)..."
    FAILED_TO_OPEN_BROWSER = "Failed to open browser: {error}"
    MANUAL_BROWSER_OPEN = "Please manually open: {url}"
    AUTHORIZATION_TIMEOUT = f"{Icons.ERROR} Authorization timed out"
    EXCHANGING_CODE = f"{Icons.ROBOT} Exchanging authorization code for access token..."
    AUTHENTICATION_SUCCESS = (
        f"{Icons.SUCCESS} Authentication successful! Token stored securely."
    )
    TOKEN_STORAGE_FAILED = f"{Icons.ERROR} Failed to store token securely"
    AUTHENTICATION_FAILED = f"{Icons.ERROR} Authentication failed: {{error}}"

    # Device flow
    GITHUB_DEVICE_FLOW = f"\n{Icons.SEARCH} GitHub Device Flow Authentication"
    VISIT_URL = "Please visit: {url}"
    ENTER_CODE = "Enter code: {code}"
    WAITING_DEVICE_AUTH = "Waiting for authorization..."


class ConfigMessages:
    """Configuration-related messages."""

    WARNING_PREFIX = f"{Icons.WARNING} Warning: {{message}}"


class Formatters:
    """Utility functions for formatting text consistently."""

    @staticmethod
    def status_icon(success: bool) -> str:
        """Return appropriate status icon based on success state."""
        return Icons.SUCCESS if success else Icons.ERROR

    @staticmethod
    def component_status(component: str, status: bool) -> str:
        """Format component status with icon and status text."""
        icon = Formatters.status_icon(status)
        status_text = StatusText.OK if status else StatusText.FAIL
        return f"{icon} {component}: {status_text}"

    @staticmethod
    def health_summary(overall_healthy: bool) -> str:
        """Format overall health status."""
        return StatusText.HEALTHY if overall_healthy else StatusText.UNHEALTHY

    @staticmethod
    def tool_list(tools: dict[str, list]) -> str:
        """Format available tools as a readable list."""
        lines = [f"{Icons.TOOLS} Available Tools:"]
        for category, tool_list in tools.items():
            lines.append(f"  {category}: {', '.join(tool_list)}")
        return "\n".join(lines)

    @staticmethod
    def config_status(agent_model: str, github_url: str, read_only: bool) -> str:
        """Format configuration status display."""
        return Templates.CONFIG_STATUS.format(
            success_icon=Icons.SUCCESS,
            agent_model=agent_model,
            github_url=github_url,
            read_only=read_only,
        )

    @staticmethod
    def token_status(token_valid: bool, token_type: str | None = None) -> str:
        """Format token validation status."""
        if token_valid and token_type:
            return f"{Icons.SUCCESS} GitHub token valid ({token_type})"
        return Messages.TOKEN_INVALID

    @staticmethod
    def error_with_code(message: str, error_code: str | None = None) -> str:
        """Format error message with optional error code."""
        base_msg = f"Error: {message}"
        if error_code:
            base_msg += f"\nError Code: {error_code}"
        return base_msg

    @staticmethod
    def metadata_display(metadata: dict[str, Any]) -> str:
        """Format metadata for display."""
        lines = [StatusText.METADATA_HEADER]
        for key, value in metadata.items():
            lines.append(f"  {key}: {value}")
        return "\n".join(lines)
