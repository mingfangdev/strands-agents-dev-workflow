"""Jira OAuth flow orchestrator for interactive authentication."""

import webbrowser

from ...utils.logger import logger
from ..callback import OAuthCallbackServer
from ..clients.jira import JiraOAuthClient
from ..models import OAuthToken
from ..secure_storage import SecureTokenStorage
from ..token_manager import TokenManager


class JiraOAuthFlow:
    def __init__(
        self,
        client_id: str,
        client_secret: str | None = None,
        scopes: list | None = None,
        callback_port: int = 8080,
    ):
        self.client_id = client_id
        self.client_secret = client_secret
        self.scopes = scopes or ["read:jira-user", "read:jira-work", "offline_access"]
        self.callback_port = callback_port
        self.callback_server = OAuthCallbackServer(callback_port)
        self.oauth_client: JiraOAuthClient | None = None
        self.token_manager: TokenManager | None = None

    def authenticate(
        self, user_id: str = "jira", timeout: int = 300
    ) -> OAuthToken | None:
        try:
            callback_url, _ = self.callback_server.start()
            self.oauth_client = JiraOAuthClient(
                client_id=self.client_id,
                client_secret=self.client_secret,
                redirect_uri=callback_url,
                scopes=self.scopes,
            )
            auth_url, state, code_verifier = self.oauth_client.get_authorization_url()
            print("\n🔐 Jira OAuth Authentication Required")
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
                self.oauth_client, storage, provider_prefix="jira"
            )
            if self.token_manager.store_token(token, user_id):
                print("✅ Authentication successful! Token stored securely.")
                logger.info(f"Jira OAuth authentication completed for user: {user_id}")
                return token
            else:
                print("❌ Failed to store token securely")
                return None
        except Exception as e:
            logger.error(f"Jira OAuth authentication failed: {e}")
            print(f"❌ Authentication failed: {str(e)}")
            return None
        finally:
            self.callback_server.stop()
