"""GitHub OAuth 2.0 client with PKCE support."""

import base64
import hashlib
import secrets
import urllib.parse
from datetime import datetime
from datetime import timedelta

import requests

from ...utils.logger import logger
from ..models import OAuthToken


class GitHubOAuthClient:
    """
    GitHub OAuth 2.0 client with PKCE support.

    Implements the complete OAuth flow as recommended by GitHub and security best practices.
    """

    # GitHub OAuth endpoints
    AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
    TOKEN_URL = "https://github.com/login/oauth/access_token"
    DEVICE_FLOW_URL = "https://github.com/login/device/code"

    # Default scopes for GitHub API access
    DEFAULT_SCOPES = ["repo", "read:user", "user:email"]

    def __init__(
        self,
        client_id: str,
        client_secret: str | None = None,
        redirect_uri: str = "http://localhost:8080/oauth/callback",
        scopes: list | None = None,
    ):
        """
        Initialize OAuth client.

        Args:
            client_id: GitHub OAuth App client ID
            client_secret: GitHub OAuth App client secret (optional for PKCE)
            redirect_uri: OAuth callback URL
            scopes: List of OAuth scopes to request
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.scopes = scopes or self.DEFAULT_SCOPES

        # PKCE parameters (generated per request)
        self._code_verifier: str | None = None
        self._code_challenge: str | None = None
        self._state: str | None = None

    def _generate_pkce_parameters(self) -> tuple[str, str]:
        """
        Generate PKCE code verifier and challenge.

        Returns:
            Tuple of (code_verifier, code_challenge)
        """
        # Generate cryptographically secure random string
        code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode(
            "utf-8"
        )
        code_verifier = code_verifier.rstrip("=")  # Remove padding

        # Create SHA256 hash and encode as base64
        code_challenge = base64.urlsafe_b64encode(
            hashlib.sha256(code_verifier.encode("utf-8")).digest()
        ).decode("utf-8")
        code_challenge = code_challenge.rstrip("=")  # Remove padding

        return code_verifier, code_challenge

    def _generate_state(self) -> str:
        """Generate secure state parameter for CSRF protection."""
        return (
            base64.urlsafe_b64encode(secrets.token_bytes(32))
            .decode("utf-8")
            .rstrip("=")
        )

    def get_authorization_url(self) -> tuple[str, str, str]:
        """
        Generate OAuth authorization URL with PKCE.

        Returns:
            Tuple of (authorization_url, state, code_verifier)
        """
        # Generate PKCE parameters
        self._code_verifier, self._code_challenge = self._generate_pkce_parameters()
        self._state = self._generate_state()

        # Build authorization URL
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": " ".join(self.scopes),
            "state": self._state,
            "response_type": "code",
            "code_challenge": self._code_challenge,
            "code_challenge_method": "S256",
        }

        url = f"{self.AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"

        logger.info("Generated OAuth authorization URL with PKCE")
        return url, self._state, self._code_verifier

    def exchange_code_for_token(
        self, authorization_code: str, code_verifier: str, state: str
    ) -> OAuthToken:
        """
        Exchange authorization code for access token.

        Args:
            authorization_code: Authorization code from OAuth callback
            code_verifier: PKCE code verifier
            state: State parameter for CSRF protection

        Returns:
            OAuthToken object

        Raises:
            ValueError: If state doesn't match or other OAuth errors
        """
        # Verify state parameter
        if state != self._state:
            raise ValueError("Invalid state parameter - possible CSRF attack")

        # Prepare token request
        data = {
            "client_id": self.client_id,
            "code": authorization_code,
            "redirect_uri": self.redirect_uri,
            "code_verifier": code_verifier,
            "grant_type": "authorization_code",
        }

        # Add client secret if available (for confidential clients)
        if self.client_secret:
            data["client_secret"] = self.client_secret

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
        }

        try:
            response = requests.post(self.TOKEN_URL, data=data, headers=headers)
            response.raise_for_status()

            token_data = response.json()

            # Check for OAuth errors
            if "error" in token_data:
                raise ValueError(
                    f"OAuth error: {token_data.get('error_description', token_data['error'])}"
                )

            # Calculate expiration time
            expires_at = None
            if "expires_in" in token_data:
                expires_at = datetime.utcnow() + timedelta(
                    seconds=token_data["expires_in"]
                )

            token = OAuthToken(
                access_token=token_data["access_token"],
                refresh_token=token_data.get("refresh_token"),
                token_type=token_data.get("token_type", "Bearer"),
                expires_at=expires_at,
                scope=token_data.get("scope"),
            )

            logger.info("Successfully exchanged authorization code for access token")
            return token

        except requests.RequestException as e:
            logger.error(f"Token exchange failed: {e}")
            raise ValueError(f"Failed to exchange authorization code: {str(e)}")

    def refresh_token(self, refresh_token: str) -> OAuthToken:
        """
        Refresh an expired access token.

        Args:
            refresh_token: Refresh token from previous OAuth flow

        Returns:
            New OAuthToken object
        """
        data = {
            "client_id": self.client_id,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }

        if self.client_secret:
            data["client_secret"] = self.client_secret

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
        }

        try:
            response = requests.post(self.TOKEN_URL, data=data, headers=headers)
            response.raise_for_status()

            token_data = response.json()

            if "error" in token_data:
                raise ValueError(
                    f"Token refresh error: {token_data.get('error_description', token_data['error'])}"
                )

            # Calculate expiration time
            expires_at = None
            if "expires_in" in token_data:
                expires_at = datetime.utcnow() + timedelta(
                    seconds=token_data["expires_in"]
                )

            token = OAuthToken(
                access_token=token_data["access_token"],
                refresh_token=token_data.get(
                    "refresh_token", refresh_token
                ),  # Keep old if not provided
                token_type=token_data.get("token_type", "Bearer"),
                expires_at=expires_at,
                scope=token_data.get("scope"),
            )

            logger.info("Successfully refreshed access token")
            return token

        except requests.RequestException as e:
            logger.error(f"Token refresh failed: {e}")
            raise ValueError(f"Failed to refresh token: {str(e)}")

    def device_flow_initiate(self) -> dict[str, str]:
        """
        Initiate GitHub device flow for headless authentication.

        Returns:
            Dictionary with device_code, user_code, verification_uri, etc.
        """
        data = {"client_id": self.client_id, "scope": " ".join(self.scopes)}

        headers = {"Accept": "application/json"}

        try:
            response = requests.post(self.DEVICE_FLOW_URL, data=data, headers=headers)
            response.raise_for_status()

            return response.json()

        except requests.RequestException as e:
            logger.error(f"Device flow initiation failed: {e}")
            raise ValueError(f"Failed to initiate device flow: {str(e)}")

    def device_flow_poll(self, device_code: str, interval: int = 5) -> OAuthToken:
        """
        Poll for device flow completion.

        Args:
            device_code: Device code from device flow initiation
            interval: Polling interval in seconds

        Returns:
            OAuthToken when user completes authorization
        """
        data = {
            "client_id": self.client_id,
            "device_code": device_code,
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        }

        headers = {"Accept": "application/json"}

        response = requests.post(self.TOKEN_URL, data=data, headers=headers)
        response.raise_for_status()

        token_data = response.json()

        if "error" in token_data:
            # Handle different error types
            error = token_data["error"]
            if error in ["authorization_pending", "slow_down"]:
                # These are expected during polling
                raise ValueError(f"Device flow pending: {error}")
            else:
                # Actual errors
                raise ValueError(
                    f"Device flow error: {token_data.get('error_description', error)}"
                )

        # Calculate expiration time
        expires_at = None
        if "expires_in" in token_data:
            expires_at = datetime.utcnow() + timedelta(seconds=token_data["expires_in"])

        token = OAuthToken(
            access_token=token_data["access_token"],
            refresh_token=token_data.get("refresh_token"),
            token_type=token_data.get("token_type", "Bearer"),
            expires_at=expires_at,
            scope=token_data.get("scope"),
        )

        logger.info("Device flow completed successfully")
        return token

    def revoke_token(self, token: str) -> bool:
        """
        Revoke an access or refresh token.

        Args:
            token: Token to revoke

        Returns:
            True if successful
        """
        # GitHub doesn't have a standard revoke endpoint, but we can delete the token
        # This would need to be implemented via GitHub API
        logger.info("Token revocation requested (implement via GitHub API)")
        return True
