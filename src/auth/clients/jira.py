"""Atlassian (Jira) OAuth 2.0 client with PKCE support."""

import base64
import hashlib
import secrets
import urllib.parse
from datetime import datetime
from datetime import timedelta

import requests

from ...utils.logger import logger
from ..models import OAuthToken


class JiraOAuthClient:
    AUTHORIZE_URL = "https://auth.atlassian.com/authorize"
    TOKEN_URL = "https://auth.atlassian.com/oauth/token"
    DEFAULT_SCOPES = ["read:jira-user", "read:jira-work", "offline_access"]

    def __init__(
        self,
        client_id: str,
        client_secret: str | None = None,
        redirect_uri: str = "http://localhost:8080/oauth/callback",
        scopes: list | None = None,
    ):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.scopes = scopes or self.DEFAULT_SCOPES
        self._code_verifier: str | None = None
        self._code_challenge: str | None = None
        self._state: str | None = None

    def _generate_pkce_parameters(self) -> tuple[str, str]:
        code_verifier = (
            base64.urlsafe_b64encode(secrets.token_bytes(32))
            .decode("utf-8")
            .rstrip("=")
        )
        code_challenge = (
            base64.urlsafe_b64encode(
                hashlib.sha256(code_verifier.encode("utf-8")).digest()
            )
            .decode("utf-8")
            .rstrip("=")
        )
        return code_verifier, code_challenge

    def _generate_state(self) -> str:
        return (
            base64.urlsafe_b64encode(secrets.token_bytes(32))
            .decode("utf-8")
            .rstrip("=")
        )

    def get_authorization_url(self) -> tuple[str, str, str]:
        self._code_verifier, self._code_challenge = self._generate_pkce_parameters()
        self._state = self._generate_state()
        params = {
            "audience": "api.atlassian.com",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": " ".join(self.scopes),
            "state": self._state,
            "response_type": "code",
            "prompt": "consent",
            "code_challenge": self._code_challenge,
            "code_challenge_method": "S256",
        }
        url = f"{self.AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"
        logger.info("Generated Jira OAuth authorization URL with PKCE")
        return url, self._state, self._code_verifier

    def exchange_code_for_token(
        self, authorization_code: str, code_verifier: str, state: str
    ) -> OAuthToken:
        if state != self._state:
            raise ValueError("Invalid state parameter - possible CSRF attack")
        data = {
            "grant_type": "authorization_code",
            "client_id": self.client_id,
            "code": authorization_code,
            "redirect_uri": self.redirect_uri,
            "code_verifier": code_verifier,
        }
        if self.client_secret:
            data["client_secret"] = self.client_secret
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        try:
            resp = requests.post(self.TOKEN_URL, json=data, headers=headers)
            resp.raise_for_status()
            td = resp.json()
            expires_at = None
            if "expires_in" in td:
                expires_at = datetime.utcnow() + timedelta(seconds=td["expires_in"])
            token = OAuthToken(
                access_token=td["access_token"],
                refresh_token=td.get("refresh_token"),
                token_type=td.get("token_type", "Bearer"),
                expires_at=expires_at,
                scope=td.get("scope"),
            )
            logger.info(
                "Successfully exchanged authorization code for Jira access token"
            )
            return token
        except requests.RequestException as e:
            logger.error(f"Jira token exchange failed: {e}")
            raise ValueError(f"Failed to exchange authorization code: {str(e)}")

    def refresh_token(self, refresh_token: str) -> OAuthToken:
        data = {
            "grant_type": "refresh_token",
            "client_id": self.client_id,
            "refresh_token": refresh_token,
        }
        if self.client_secret:
            data["client_secret"] = self.client_secret
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        try:
            resp = requests.post(self.TOKEN_URL, json=data, headers=headers)
            resp.raise_for_status()
            td = resp.json()
            expires_at = None
            if "expires_in" in td:
                expires_at = datetime.utcnow() + timedelta(seconds=td["expires_in"])
            token = OAuthToken(
                access_token=td["access_token"],
                refresh_token=td.get("refresh_token", refresh_token),
                token_type=td.get("token_type", "Bearer"),
                expires_at=expires_at,
                scope=td.get("scope"),
            )
            logger.info("Successfully refreshed Jira access token")
            return token
        except requests.RequestException as e:
            logger.error(f"Jira token refresh failed: {e}")
            raise ValueError(f"Failed to refresh token: {str(e)}")
