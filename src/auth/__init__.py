"""Authentication module for OAuth and token management (GitHub, Jira)."""

from .clients.github import GitHubOAuthClient
from .clients.jira import JiraOAuthClient
from .models import OAuthToken
from .secure_storage import SecureTokenStorage
from .token_manager import TokenManager

__all__ = [
    "GitHubOAuthClient",
    "JiraOAuthClient",
    "TokenManager",
    "SecureTokenStorage",
    "OAuthToken",
]
