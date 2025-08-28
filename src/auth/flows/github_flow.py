"""GitHub OAuth flow orchestrator for interactive authentication."""

import time
import webbrowser

from ...utils.logger import logger
from ..callback import OAuthCallbackServer
from ..clients.github import GitHubOAuthClient
from ..models import OAuthToken
from ..secure_storage import SecureTokenStorage
from ..token_manager import TokenManager


class GitHubOAuthFlow:
    """
    Complete GitHub OAuth flow orchestrator.

    Handles the full OAuth 2.0 + PKCE flow with browser-based user consent.
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str | None = None,
        scopes: list | None = None,
        callback_port: int = 8080,
    ):
        self.client_id = client_id
        self.client_secret = client_secret
        self.scopes = scopes or ["repo", "read:user", "user:email"]
        self.callback_port = callback_port
        self.callback_server = OAuthCallbackServer(callback_port)
        self.oauth_client: GitHubOAuthClient | None = None
        self.token_manager: TokenManager | None = None

    def authenticate(
        self, user_id: str = "default", timeout: int = 300
    ) -> OAuthToken | None:
        try:
            callback_url, _ = self.callback_server.start()
            self.oauth_client = GitHubOAuthClient(
                client_id=self.client_id,
                client_secret=self.client_secret,
                redirect_uri=callback_url,
                scopes=self.scopes,
            )
            auth_url, state, code_verifier = self.oauth_client.get_authorization_url()
            print("\n🔐 GitHub OAuth Authentication Required")
            print("Opening browser for authorization...")
            print(f"If the browser doesn't open, visit: {auth_url}")
            print(f"Waiting for authorization (timeout: {timeout} seconds)...")
            try:
                webbrowser.open(auth_url)
            except Exception as e:
                logger.warning(f"Failed to open browser: {e}")
                print(f"Please manually open: {auth_url}")
            result = self.callback_server.wait_for_callback(timeout)
            if not result:
                print("❌ Authorization timed out")
                return None
            if "error" in result:
                print(
                    f"❌ Authorization failed: {result.get('error_description', result['error'])}"
                )
                return None
            print("🔄 Exchanging authorization code for access token...")
            token = self.oauth_client.exchange_code_for_token(
                authorization_code=result["code"],
                code_verifier=code_verifier,
                state=result["state"],
            )
            storage = SecureTokenStorage()
            self.token_manager = TokenManager(
                self.oauth_client, storage, provider_prefix="github"
            )
            if self.token_manager.store_token(token, user_id):
                print("✅ Authentication successful! Token stored securely.")
                logger.info(f"OAuth authentication completed for user: {user_id}")
                return token
            else:
                print("❌ Failed to store token securely")
                return None
        except Exception as e:
            logger.error(f"OAuth authentication failed: {e}")
            print(f"❌ Authentication failed: {str(e)}")
            return None
        finally:
            self.callback_server.stop()

    def device_flow_authenticate(self, user_id: str = "default") -> OAuthToken | None:
        try:
            self.oauth_client = GitHubOAuthClient(
                client_id=self.client_id,
                client_secret=self.client_secret,
                scopes=self.scopes,
            )
            print("\n🔐 GitHub Device Flow Authentication")
            device_info = self.oauth_client.device_flow_initiate()
            print(f"Please visit: {device_info['verification_uri']}")
            print(f"Enter code: {device_info['user_code']}")
            print("Waiting for authorization...")
            interval = device_info.get("interval", 5)
            expires_in = device_info.get("expires_in", 900)
            start_time = time.time()
            while time.time() - start_time < float(expires_in):
                try:
                    token = self.oauth_client.device_flow_poll(
                        device_info["device_code"], int(interval)
                    )
                    storage = SecureTokenStorage()
                    self.token_manager = TokenManager(
                        self.oauth_client, storage, provider_prefix="github"
                    )
                    if self.token_manager.store_token(token, user_id):
                        print("✅ Authentication successful! Token stored securely.")
                        logger.info(
                            f"Device flow authentication completed for user: {user_id}"
                        )
                        return token
                    else:
                        print("❌ Failed to store token securely")
                        return None
                except ValueError as e:
                    error_msg = str(e)
                    if "authorization_pending" in error_msg:
                        time.sleep(float(interval))
                        continue
                    elif "slow_down" in error_msg:
                        interval = int(interval) + 5
                        time.sleep(float(interval))
                        continue
                    else:
                        print(f"❌ Device flow failed: {error_msg}")
                        return None
            print("❌ Device flow timed out")
            return None
        except Exception as e:
            logger.error(f"Device flow authentication failed: {e}")
            print(f"❌ Authentication failed: {str(e)}")
            return None

    def get_stored_token(self, user_id: str = "default") -> OAuthToken | None:
        try:
            storage = SecureTokenStorage()
            self.oauth_client = GitHubOAuthClient(
                client_id=self.client_id, client_secret=self.client_secret
            )
            self.token_manager = TokenManager(
                self.oauth_client, storage, provider_prefix="github"
            )
            return self.token_manager.get_valid_token(user_id)
        except Exception as e:
            logger.error(f"Failed to retrieve stored token: {e}")
            return None

    def revoke_stored_token(self, user_id: str = "default") -> bool:
        try:
            storage = SecureTokenStorage()
            if self.oauth_client:
                self.token_manager = TokenManager(
                    self.oauth_client, storage, provider_prefix="github"
                )
                return self.token_manager.revoke_token(user_id)
            else:
                return storage.delete_token(f"github-{user_id}")
        except Exception as e:
            logger.error(f"Failed to revoke token: {e}")
            return False
