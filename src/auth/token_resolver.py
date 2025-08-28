"""
Token resolver for GitHub authentication with OAuth and PAT support.
"""

import os
from datetime import datetime
from datetime import timedelta

from ..config.settings import Settings
from ..utils.error_handler import handle_error
from ..utils.logger import get_logger
from .secure_storage import SecureTokenStorage

logger = get_logger(__name__)


class TokenResolver:
    """
    Unified token resolver for GitHub authentication.
    Handles both OAuth tokens and Personal Access Tokens.
    """

    def __init__(self):
        """Initialize the token resolver."""
        self.settings = Settings()
        self.storage = SecureTokenStorage()
        self._cached_token: str | None = None
        self._token_expires_at: datetime | None = None

        logger.info("Token resolver initialized")

    async def get_github_token(self) -> str | None:
        """
        Get a valid GitHub token using the best available method.

        Priority order:
        1. Valid cached OAuth token
        2. Fresh OAuth token from storage
        3. Personal Access Token from environment
        4. GitHub CLI token (gh auth token)

        Returns:
            Valid GitHub token or None if authentication fails
        """
        try:
            # Check cached OAuth token first
            if self._is_token_valid():
                logger.debug("Using cached OAuth token")
                return self._cached_token

            # Try to get OAuth token from storage
            oauth_token = self._get_oauth_token()
            if oauth_token:
                self._cache_token(oauth_token)
                logger.info("Retrieved OAuth token from storage")
                return oauth_token

            # Fallback to PAT
            pat_token = self._get_pat_token()
            if pat_token:
                logger.info("Using Personal Access Token")
                return pat_token

            # Final fallback to GitHub CLI
            gh_cli_token = self._get_github_cli_token()
            if gh_cli_token:
                logger.info("Using GitHub CLI token")
                return gh_cli_token

            logger.warning("No GitHub authentication available")
            return None

        except Exception as e:
            logger.error(f"Token resolution failed: {str(e)}")
            handle_error(e, context="token_resolution")
            return None

    def _get_oauth_token(self) -> str | None:
        """Get OAuth token from secure storage."""
        try:
            token = self.storage.retrieve_token("github-cli")
            if token and not token.is_expired():
                return token.access_token
            return None

        except Exception as e:
            logger.warning(f"OAuth token retrieval failed: {str(e)}")
            return None

    def _get_pat_token(self) -> str | None:
        """Get Personal Access Token from environment."""
        pat = os.getenv("GITHUB_PAT")
        if pat and pat.strip():
            return pat.strip()
        return None

    def _get_github_cli_token(self) -> str | None:
        """Get GitHub token from GitHub CLI command."""
        try:
            import subprocess

            # Try to get token from GitHub CLI
            result = subprocess.run(
                ["gh", "auth", "token"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )

            if result.returncode == 0:
                token = result.stdout.strip()
                if token and token.startswith(("ghp_", "gho_", "ghu_", "ghs_", "ghr_")):
                    logger.debug("Retrieved token from GitHub CLI")
                    return token
                else:
                    logger.warning("GitHub CLI returned unexpected token format")
                    return None
            else:
                logger.debug(
                    f"GitHub CLI not authenticated or available: {result.stderr}"
                )
                return None

        except (
            subprocess.TimeoutExpired,
            FileNotFoundError,
            subprocess.SubprocessError,
        ):
            logger.debug("GitHub CLI not available or not authenticated")
            return None
        except Exception as e:
            logger.warning(f"Unexpected error getting GitHub CLI token: {e}")
            return None

    def _cache_token(self, token: str, expires_in: int = 3600) -> None:
        """Cache token with expiration."""
        self._cached_token = token
        self._token_expires_at = datetime.now() + timedelta(
            seconds=expires_in - 300
        )  # 5 min buffer
        logger.debug("Token cached successfully")

    def _is_token_valid(self) -> bool:
        """Check if cached token is still valid."""
        if not self._cached_token or not self._token_expires_at:
            return False

        return datetime.now() < self._token_expires_at

    async def get_jira_token(self) -> str | None:
        try:
            jira_pat = os.getenv("JIRA_API_TOKEN")
            if jira_pat:
                return jira_pat.strip()
            token = self.storage.retrieve_token("jira-cli")
            if token and not token.is_expired():
                return token.access_token
            return None
        except Exception:
            return None

    async def refresh_token(self) -> str | None:
        """Force refresh of the current token."""
        logger.info("Forcing token refresh")
        self._cached_token = None
        self._token_expires_at = None
        return await self.get_github_token()

    def clear_cache(self) -> None:
        """Clear cached token."""
        self._cached_token = None
        self._token_expires_at = None
        logger.debug("Token cache cleared")

    async def validate_token(self, token: str) -> bool:
        """Validate a GitHub token by making a test API call."""
        try:
            import aiohttp

            headers = {
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "code-assistant/1.0",
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(
                    "https://api.github.com/user", headers=headers
                ) as response:
                    return response.status == 200

        except Exception as e:
            logger.warning(f"Token validation failed: {str(e)}")
            return False

    async def get_token_info(self) -> dict:
        """Get information about the current token."""
        token = await self.get_github_token()
        if not token:
            return {"status": "no_token", "type": None}

        # Determine token type
        token_type = "pat" if token.startswith("ghp_") else "oauth"

        # Validate token
        is_valid = await self.validate_token(token)

        return {
            "status": "valid" if is_valid else "invalid",
            "type": token_type,
            "cached": self._is_token_valid(),
            "expires_at": self._token_expires_at.isoformat()
            if self._token_expires_at
            else None,
        }


# Legacy function for backward compatibility
def get_github_access_token(user_id: str = "cli") -> str | None:
    """Legacy function for backward compatibility."""
    storage = SecureTokenStorage()
    token = storage.retrieve_token(f"github-{user_id}")
    if token and not token.is_expired():
        return token.access_token
    return None
