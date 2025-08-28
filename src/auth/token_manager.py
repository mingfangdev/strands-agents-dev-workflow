"""Token management with automatic refresh and lifecycle handling."""

import threading
from collections.abc import Callable
from datetime import datetime
from datetime import timedelta
from typing import Any

from ..utils.logger import logger
from .models import OAuthToken
from .secure_storage import SecureTokenStorage


class TokenManager:
    """
    OAuth token manager with automatic refresh and secure storage.

    Handles the complete token lifecycle including:
    - Secure token storage
    - Automatic token refresh
    - Token expiration monitoring
    - Background refresh tasks
    """

    def __init__(
        self,
        oauth_client: Any,
        storage: SecureTokenStorage | None = None,
        auto_refresh: bool = True,
        refresh_threshold_minutes: int = 5,
        provider_prefix: str = "github",
    ):
        """
        Initialize token manager.

        Args:
            oauth_client: GitHub OAuth client for token operations
            storage: Secure storage implementation (auto-created if None)
            auto_refresh: Whether to automatically refresh expiring tokens
            refresh_threshold_minutes: Minutes before expiry to trigger refresh
        """
        self.oauth_client = oauth_client
        self.storage = storage or SecureTokenStorage()
        self.auto_refresh = auto_refresh
        self.refresh_threshold = timedelta(minutes=refresh_threshold_minutes)
        self._prefix = provider_prefix

        # Token cache and refresh state
        self._current_token: OAuthToken | None = None
        self._refresh_lock = threading.Lock()
        self._refresh_thread: threading.Thread | None = None
        self._stop_refresh = threading.Event()

        # Callbacks
        self._token_refreshed_callback: Callable[[OAuthToken], None] | None = None
        self._token_expired_callback: Callable[[], None] | None = None

        logger.info(
            f"Token manager initialized with {self.storage.get_storage_type()} storage"
        )

    def set_token_refreshed_callback(self, callback: Callable[[OAuthToken], None]):
        """Set callback to be called when token is refreshed."""
        self._token_refreshed_callback = callback

    def set_token_expired_callback(self, callback: Callable[[], None]):
        """Set callback to be called when token expires and cannot be refreshed."""
        self._token_expired_callback = callback

    def store_token(self, token: OAuthToken, user_id: str = "default") -> bool:
        """
        Store token securely and start automatic refresh if enabled.

        Args:
            token: OAuth token to store
            user_id: User identifier for token storage

        Returns:
            True if stored successfully
        """
        key = f"{self._prefix}-{user_id}"

        if self.storage.store_token(key, token):
            self._current_token = token

            if self.auto_refresh and token.refresh_token:
                self._start_refresh_monitor()

            logger.info(f"Token stored and refresh monitor started for user: {user_id}")
            return True

        return False

    def get_valid_token(self, user_id: str = "default") -> OAuthToken | None:
        """
        Get a valid access token, refreshing if necessary.

        Args:
            user_id: User identifier for token retrieval

        Returns:
            Valid OAuthToken or None if unavailable
        """
        key = f"{self._prefix}-{user_id}"

        # Load from storage if not in memory
        if not self._current_token:
            self._current_token = self.storage.retrieve_token(key)

        if not self._current_token:
            logger.warning(f"No token found for user: {user_id}")
            return None

        # Check if token needs refresh
        if self._should_refresh_token(self._current_token):
            logger.info("Token needs refresh, attempting refresh...")
            refreshed_token = self._refresh_token_sync(self._current_token)

            if refreshed_token:
                # Update storage and cache
                self.storage.store_token(key, refreshed_token)
                self._current_token = refreshed_token

                # Notify callback
                if self._token_refreshed_callback:
                    self._token_refreshed_callback(refreshed_token)

                logger.info("Token refreshed successfully")
                return refreshed_token
            else:
                logger.error("Token refresh failed")
                # Notify expiration callback
                if self._token_expired_callback:
                    self._token_expired_callback()
                return None

        return self._current_token

    def _should_refresh_token(self, token: OAuthToken) -> bool:
        """Check if token should be refreshed."""
        if not token.expires_at or not token.refresh_token:
            return False

        # Refresh if token expires within threshold
        time_until_expiry = token.expires_at - datetime.utcnow()
        return time_until_expiry <= self.refresh_threshold

    def _refresh_token_sync(self, token: OAuthToken) -> OAuthToken | None:
        """Synchronously refresh a token."""
        if not token.refresh_token:
            logger.warning("No refresh token available")
            return None

        try:
            with self._refresh_lock:
                return self.oauth_client.refresh_token(token.refresh_token)
        except Exception as e:
            logger.error(f"Token refresh failed: {e}")
            return None

    def _start_refresh_monitor(self):
        """Start background thread to monitor token expiration."""
        if self._refresh_thread and self._refresh_thread.is_alive():
            return  # Already running

        self._stop_refresh.clear()
        self._refresh_thread = threading.Thread(
            target=self._refresh_monitor_loop, daemon=True, name="TokenRefreshMonitor"
        )
        self._refresh_thread.start()
        logger.info("Token refresh monitor started")

    def _refresh_monitor_loop(self):
        """Background loop to monitor and refresh tokens."""
        while not self._stop_refresh.is_set():
            try:
                if self._current_token and self._should_refresh_token(
                    self._current_token
                ):
                    logger.info("Background token refresh triggered")

                    refreshed_token = self._refresh_token_sync(self._current_token)
                    if refreshed_token:
                        # Update storage and cache
                        self.storage.store_token(
                            f"{self._prefix}-default", refreshed_token
                        )
                        self._current_token = refreshed_token

                        # Notify callback
                        if self._token_refreshed_callback:
                            self._token_refreshed_callback(refreshed_token)

                        logger.info("Background token refresh completed")
                    else:
                        logger.error("Background token refresh failed")
                        # Notify expiration callback
                        if self._token_expired_callback:
                            self._token_expired_callback()

                # Check every 60 seconds
                self._stop_refresh.wait(timeout=60)

            except Exception as e:
                logger.error(f"Error in token refresh monitor: {e}")
                self._stop_refresh.wait(timeout=60)

    def revoke_token(self, user_id: str = "default") -> bool:
        """
        Revoke and delete stored token.

        Args:
            user_id: User identifier for token deletion

        Returns:
            True if revoked successfully
        """
        key = f"{self._prefix}-{user_id}"
        token = self.storage.retrieve_token(key)

        if token:
            # Stop refresh monitor
            self.stop_refresh_monitor()

            # Revoke with GitHub (if supported)
            try:
                self.oauth_client.revoke_token(token.access_token)
            except Exception as e:
                logger.warning(f"Token revocation failed: {e}")

            # Delete from storage
            success = self.storage.delete_token(key)
            if success:
                self._current_token = None
                logger.info(f"Token revoked and deleted for user: {user_id}")

            return success

        return True  # No token to revoke

    def stop_refresh_monitor(self):
        """Stop the background refresh monitor."""
        if self._refresh_thread and self._refresh_thread.is_alive():
            self._stop_refresh.set()
            self._refresh_thread.join(timeout=5)
            logger.info("Token refresh monitor stopped")

    def get_token_status(self, user_id: str = "default") -> dict:
        """
        Get current token status information.

        Args:
            user_id: User identifier

        Returns:
            Dictionary with token status information
        """
        key = f"{self._prefix}-{user_id}"
        token = self.storage.retrieve_token(key)

        if not token:
            return {
                "has_token": False,
                "is_valid": False,
                "expires_at": None,
                "time_until_expiry": None,
                "needs_refresh": False,
                "has_refresh_token": False,
            }

        time_until_expiry = None
        if token.expires_at:
            time_until_expiry = token.expires_at - datetime.utcnow()

        return {
            "has_token": True,
            "is_valid": not token.is_expired(),
            "expires_at": token.expires_at.isoformat() if token.expires_at else None,
            "time_until_expiry": str(time_until_expiry) if time_until_expiry else None,
            "needs_refresh": self._should_refresh_token(token),
            "has_refresh_token": bool(token.refresh_token),
            "scope": token.scope,
            "storage_type": self.storage.get_storage_type(),
        }

    def __del__(self):
        """Cleanup when manager is destroyed."""
        self.stop_refresh_monitor()
