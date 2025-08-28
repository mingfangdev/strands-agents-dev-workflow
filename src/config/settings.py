"""Configuration settings for the Code Agent."""

import os

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Configuration settings loaded from environment variables."""

    # AWS Configuration
    AWS_DEFAULT_REGION: str = os.getenv(
        "AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "ap-southeast-2")
    )

    # AWS Credentials (from authenticate command or explicit)
    AWS_ACCESS_KEY_ID: str | None = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: str | None = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_SESSION_TOKEN: str | None = os.getenv("AWS_SESSION_TOKEN")

    # Bedrock Model Configuration
    BEDROCK_MODEL_ID: str = os.getenv(
        "BEDROCK_MODEL_ID", "anthropic.claude-3-5-sonnet-20241022-v2:0"
    )

    # Strands Configuration
    STRANDS_TOOL_CONSOLE_MODE: str | None = os.getenv("STRANDS_TOOL_CONSOLE_MODE")

    # Debugging Configuration
    DEBUG_MCP: bool = os.getenv("DEBUG_MCP", "false").lower() in ("true", "1", "yes")

    # GitHub Configuration
    GITHUB_PAT: str | None = os.getenv("GITHUB_PAT")
    GITHUB_MCP_URL: str = os.getenv(
        "GITHUB_MCP_URL", "https://api.githubcopilot.com/mcp/"
    )
    GITHUB_TOOLSETS: str = os.getenv("GITHUB_TOOLSETS", "repos,issues,files")
    GITHUB_READ_ONLY: bool = os.getenv("GITHUB_READ_ONLY", "0").lower() in (
        "1",
        "true",
        "yes",
    )

    # Jira Configuration
    JIRA_BASE_URL: str = os.getenv("JIRA_BASE_URL", "https://api.atlassian.com")
    JIRA_CLOUD_ID: str | None = os.getenv("JIRA_CLOUD_ID")  # Auto-discovered if not set

    # Agent Configuration
    AGENT_NAME: str = os.getenv("AGENT_NAME", "CodeAgent")
    AGENT_MODEL: str = os.getenv(
        "AGENT_MODEL", "anthropic.claude-3-5-sonnet-20241022-v2:0"
    )
    MAX_ITERATIONS: int = int(os.getenv("MAX_ITERATIONS", "10"))
    ENABLE_STREAMING: bool = os.getenv("ENABLE_STREAMING", "false").lower() in (
        "1",
        "true",
        "yes",
    )

    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = os.getenv(
        "LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # File Operations Configuration
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB default
    ALLOWED_FILE_EXTENSIONS: list = os.getenv(
        "ALLOWED_FILE_EXTENSIONS", ".txt,.md,.py,.js,.json,.yaml,.yml,.xml,.csv"
    ).split(",")

    # Playground Configuration
    PLAYGROUND_DIR: str = os.getenv("PLAYGROUND_DIR", "playground")
    PLAYGROUND_AUTO_CLEANUP: bool = os.getenv(
        "PLAYGROUND_AUTO_CLEANUP", "true"
    ).lower() in (
        "1",
        "true",
        "yes",
    )
    PLAYGROUND_MAX_AGE_HOURS: int = int(os.getenv("PLAYGROUND_MAX_AGE_HOURS", "24"))

    @classmethod
    def validate(cls) -> bool:
        """Validate that required settings are present."""
        required_settings = []
        warnings = []

        # Check AWS credentials (from authenticate command or explicit)
        if not cls._has_aws_credentials():
            required_settings.append(
                "AWS credentials (run 'aws sso login --profile wealth-dev-au' or set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY)"
            )

        # Check GitHub authentication configuration (optional for local file operations)
        if not cls._has_github_auth():
            warnings.append(
                "GitHub authentication not configured - GitHub features will be unavailable"
            )

        if required_settings:
            raise ValueError(
                f"Missing required configuration: {', '.join(required_settings)}"
            )

        if warnings:
            for warning in warnings:
                print(f"⚠️  Warning: {warning}")

        return True

    @classmethod
    def _has_aws_credentials(cls) -> bool:
        """Check if AWS credentials are available (from authenticate command or explicit)."""
        # Check if we have the basic required credentials
        return bool(cls.AWS_ACCESS_KEY_ID and cls.AWS_SECRET_ACCESS_KEY)

    @classmethod
    def _has_oauth_config(cls) -> bool:
        """Check if OAuth configuration is available."""
        # OAuth is handled by the remote MCP server, no local config needed
        return True

    @classmethod
    def _get_gh_token(cls) -> str | None:
        """Get token from GitHub CLI if available."""
        try:
            import subprocess

            result = subprocess.run(
                ["gh", "auth", "token"], capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        return None

    @classmethod
    def _has_github_auth(cls) -> bool:
        """Check if any GitHub authentication is available."""
        return bool(cls.GITHUB_PAT or cls._has_oauth_config() or cls._get_gh_token())

    @classmethod
    def get_github_headers(cls, oauth_token: str | None = None) -> dict:
        headers = {"Content-Type": "application/json"}
        if oauth_token:
            headers["Authorization"] = f"Bearer {oauth_token}"
            return headers
        try:
            from ..auth.token_resolver import get_github_access_token

            resolved = get_github_access_token("cli")
        except Exception:
            resolved = None
        if resolved:
            headers["Authorization"] = f"Bearer {resolved}"
            return headers
        if cls.GITHUB_PAT:
            headers["Authorization"] = f"Bearer {cls.GITHUB_PAT}"
            return headers
        gh_token = cls._get_gh_token()
        if gh_token:
            headers["Authorization"] = f"Bearer {gh_token}"
        return headers

    @classmethod
    def to_dict(cls) -> dict:
        """Convert settings to dictionary (excluding sensitive data)."""
        return {
            "AWS_DEFAULT_REGION": cls.AWS_DEFAULT_REGION,
            "BEDROCK_MODEL_ID": cls.BEDROCK_MODEL_ID,
            "GITHUB_MCP_URL": cls.GITHUB_MCP_URL,
            "GITHUB_TOOLSETS": cls.GITHUB_TOOLSETS,
            "GITHUB_READ_ONLY": cls.GITHUB_READ_ONLY,
            "AGENT_NAME": cls.AGENT_NAME,
            "AGENT_MODEL": cls.AGENT_MODEL,
            "MAX_ITERATIONS": cls.MAX_ITERATIONS,
            "ENABLE_STREAMING": cls.ENABLE_STREAMING,
            "LOG_LEVEL": cls.LOG_LEVEL,
            "MAX_FILE_SIZE": cls.MAX_FILE_SIZE,
            "ALLOWED_FILE_EXTENSIONS": cls.ALLOWED_FILE_EXTENSIONS,
            "PLAYGROUND_DIR": cls.PLAYGROUND_DIR,
            "PLAYGROUND_AUTO_CLEANUP": cls.PLAYGROUND_AUTO_CLEANUP,
            "PLAYGROUND_MAX_AGE_HOURS": cls.PLAYGROUND_MAX_AGE_HOURS,
            "GITHUB_PAT_CONFIGURED": bool(cls.GITHUB_PAT),
            "GITHUB_CLI_AVAILABLE": bool(cls._get_gh_token()),
            "AWS_CREDENTIALS_CONFIGURED": cls._has_aws_credentials(),
        }
