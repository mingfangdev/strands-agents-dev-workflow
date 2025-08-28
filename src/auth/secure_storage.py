"""Secure token storage using system keychain and credential managers."""

import json
import platform
from abc import ABC
from abc import abstractmethod

from ..utils.logger import logger
from .models import OAuthToken


class TokenStorage(ABC):
    """Abstract base class for token storage implementations."""

    @abstractmethod
    def store_token(self, key: str, token: OAuthToken) -> bool:
        """Store a token securely."""
        pass

    @abstractmethod
    def retrieve_token(self, key: str) -> OAuthToken | None:
        """Retrieve a stored token."""
        pass

    @abstractmethod
    def delete_token(self, key: str) -> bool:
        """Delete a stored token."""
        pass

    @abstractmethod
    def list_keys(self) -> list[str]:
        """List all stored token keys."""
        pass


class MacOSKeychainStorage(TokenStorage):
    """macOS Keychain token storage implementation."""

    SERVICE_NAME = "CodeAgent-OAuth"

    def __init__(self):
        """Initialize macOS keychain storage."""
        try:
            import keyring

            self.keyring = keyring
        except ImportError:
            raise ImportError("keyring package required for macOS Keychain storage")

    def store_token(self, key: str, token: OAuthToken) -> bool:
        """Store token in macOS Keychain."""
        try:
            token_json = json.dumps(token.to_dict())
            self.keyring.set_password(self.SERVICE_NAME, key, token_json)
            logger.info(f"Token stored securely in macOS Keychain for key: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to store token in macOS Keychain: {e}")
            return False

    def retrieve_token(self, key: str) -> OAuthToken | None:
        """Retrieve token from macOS Keychain."""
        try:
            token_json = self.keyring.get_password(self.SERVICE_NAME, key)
            if token_json:
                token_data = json.loads(token_json)
                return OAuthToken.from_dict(token_data)
            return None
        except Exception as e:
            logger.error(f"Failed to retrieve token from macOS Keychain: {e}")
            return None

    def delete_token(self, key: str) -> bool:
        """Delete token from macOS Keychain."""
        try:
            self.keyring.delete_password(self.SERVICE_NAME, key)
            logger.info(f"Token deleted from macOS Keychain for key: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete token from macOS Keychain: {e}")
            return False

    def list_keys(self) -> list[str]:
        """List stored token keys (not directly supported by keyring)."""
        # macOS Keychain doesn't provide easy enumeration
        # Return known keys or implement via system calls
        logger.warning("Key enumeration not supported for macOS Keychain")
        return []


class WindowsCredentialStorage(TokenStorage):
    """Windows Credential Manager token storage implementation."""

    TARGET_PREFIX = "CodeAgent-OAuth"

    def __init__(self):
        """Initialize Windows credential storage."""
        try:
            import keyring

            self.keyring = keyring
        except ImportError:
            raise ImportError("keyring package required for Windows Credential Manager")

    def store_token(self, key: str, token: OAuthToken) -> bool:
        """Store token in Windows Credential Manager."""
        try:
            token_json = json.dumps(token.to_dict())
            target = f"{self.TARGET_PREFIX}-{key}"
            self.keyring.set_password(target, "token", token_json)
            logger.info(
                f"Token stored securely in Windows Credential Manager for key: {key}"
            )
            return True
        except Exception as e:
            logger.error(f"Failed to store token in Windows Credential Manager: {e}")
            return False

    def retrieve_token(self, key: str) -> OAuthToken | None:
        """Retrieve token from Windows Credential Manager."""
        try:
            target = f"{self.TARGET_PREFIX}-{key}"
            token_json = self.keyring.get_password(target, "token")
            if token_json:
                token_data = json.loads(token_json)
                return OAuthToken.from_dict(token_data)
            return None
        except Exception as e:
            logger.error(
                f"Failed to retrieve token from Windows Credential Manager: {e}"
            )
            return None

    def delete_token(self, key: str) -> bool:
        """Delete token from Windows Credential Manager."""
        try:
            target = f"{self.TARGET_PREFIX}-{key}"
            self.keyring.delete_password(target, "token")
            logger.info(f"Token deleted from Windows Credential Manager for key: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete token from Windows Credential Manager: {e}")
            return False

    def list_keys(self) -> list[str]:
        """List stored token keys."""
        logger.warning(
            "Key enumeration not directly supported for Windows Credential Manager"
        )
        return []


class LinuxSecretServiceStorage(TokenStorage):
    """Linux Secret Service token storage implementation."""

    SERVICE_NAME = "CodeAgent-OAuth"

    def __init__(self):
        """Initialize Linux Secret Service storage."""
        try:
            import keyring

            self.keyring = keyring
        except ImportError:
            raise ImportError("keyring package required for Linux Secret Service")

    def store_token(self, key: str, token: OAuthToken) -> bool:
        """Store token in Linux Secret Service."""
        try:
            token_json = json.dumps(token.to_dict())
            self.keyring.set_password(self.SERVICE_NAME, key, token_json)
            logger.info(f"Token stored securely in Linux Secret Service for key: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to store token in Linux Secret Service: {e}")
            return False

    def retrieve_token(self, key: str) -> OAuthToken | None:
        """Retrieve token from Linux Secret Service."""
        try:
            token_json = self.keyring.get_password(self.SERVICE_NAME, key)
            if token_json:
                token_data = json.loads(token_json)
                return OAuthToken.from_dict(token_data)
            return None
        except Exception as e:
            logger.error(f"Failed to retrieve token from Linux Secret Service: {e}")
            return None

    def delete_token(self, key: str) -> bool:
        """Delete token from Linux Secret Service."""
        try:
            self.keyring.delete_password(self.SERVICE_NAME, key)
            logger.info(f"Token deleted from Linux Secret Service for key: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete token from Linux Secret Service: {e}")
            return False

    def list_keys(self) -> list[str]:
        """List stored token keys."""
        logger.warning(
            "Key enumeration not directly supported for Linux Secret Service"
        )
        return []


class FileBasedStorage(TokenStorage):
    """
    File-based token storage with encryption (fallback option).

    WARNING: This is less secure than system keychains and should only be used
    when proper credential managers are not available.
    """

    def __init__(self, storage_path: str = ".oauth_tokens"):
        """
        Initialize file-based storage.

        Args:
            storage_path: Path to encrypted token storage file
        """
        self.storage_path = storage_path
        try:
            from cryptography.fernet import Fernet

            self.fernet = Fernet
            # Generate or load encryption key
            self._init_encryption()
        except ImportError:
            raise ImportError(
                "cryptography package required for file-based token storage"
            )

    def _init_encryption(self):
        """Initialize encryption key for file storage."""
        import os

        key_path = f"{self.storage_path}.key"

        if os.path.exists(key_path):
            with open(key_path, "rb") as f:
                key = f.read()
        else:
            key = self.fernet.generate_key()
            with open(key_path, "wb") as f:
                f.write(key)
            # Set restrictive permissions
            os.chmod(key_path, 0o600)

        self.cipher = self.fernet(key)

    def _load_storage(self) -> dict:
        """Load and decrypt token storage file."""
        import os

        if not os.path.exists(self.storage_path):
            return {}

        try:
            with open(self.storage_path, "rb") as f:
                encrypted_data = f.read()

            decrypted_data = self.cipher.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode("utf-8"))
        except Exception as e:
            logger.error(f"Failed to load token storage: {e}")
            return {}

    def _save_storage(self, data: dict) -> bool:
        """Encrypt and save token storage file."""
        import os

        try:
            json_data = json.dumps(data).encode("utf-8")
            encrypted_data = self.cipher.encrypt(json_data)

            with open(self.storage_path, "wb") as f:
                f.write(encrypted_data)

            # Set restrictive permissions
            os.chmod(self.storage_path, 0o600)
            return True
        except Exception as e:
            logger.error(f"Failed to save token storage: {e}")
            return False

    def store_token(self, key: str, token: OAuthToken) -> bool:
        """Store token in encrypted file."""
        storage = self._load_storage()
        storage[key] = token.to_dict()
        success = self._save_storage(storage)
        if success:
            logger.info(f"Token stored in encrypted file for key: {key}")
        return success

    def retrieve_token(self, key: str) -> OAuthToken | None:
        """Retrieve token from encrypted file."""
        storage = self._load_storage()
        token_data = storage.get(key)
        if token_data:
            return OAuthToken.from_dict(token_data)
        return None

    def delete_token(self, key: str) -> bool:
        """Delete token from encrypted file."""
        storage = self._load_storage()
        if key in storage:
            del storage[key]
            success = self._save_storage(storage)
            if success:
                logger.info(f"Token deleted from encrypted file for key: {key}")
            return success
        return True  # Key didn't exist, consider it successful

    def list_keys(self) -> list[str]:
        """List all stored token keys."""
        storage = self._load_storage()
        return list(storage.keys())


class SecureTokenStorage:
    """
    Platform-aware secure token storage factory.

    Automatically selects the most appropriate storage backend for the current platform.
    """

    def __init__(self, fallback_to_file: bool = True):
        """
        Initialize secure token storage.

        Args:
            fallback_to_file: Whether to fallback to file-based storage if system storage fails
        """
        self.fallback_to_file = fallback_to_file
        self._storage = self._create_storage()

    def _create_storage(self) -> TokenStorage:
        """Create appropriate storage backend for current platform."""
        system = platform.system().lower()

        try:
            if system == "darwin":  # macOS
                return MacOSKeychainStorage()
            elif system == "windows":
                return WindowsCredentialStorage()
            elif system == "linux":
                return LinuxSecretServiceStorage()
            else:
                logger.warning(f"Unsupported platform: {system}")
                if self.fallback_to_file:
                    logger.info("Falling back to encrypted file storage")
                    return FileBasedStorage()
                else:
                    raise RuntimeError(
                        f"No secure storage available for platform: {system}"
                    )

        except ImportError as e:
            logger.warning(f"System credential manager not available: {e}")
            if self.fallback_to_file:
                logger.info("Falling back to encrypted file storage")
                return FileBasedStorage()
            else:
                raise

    def store_token(self, key: str, token: OAuthToken) -> bool:
        """Store a token securely."""
        return self._storage.store_token(key, token)

    def retrieve_token(self, key: str) -> OAuthToken | None:
        """Retrieve a stored token."""
        return self._storage.retrieve_token(key)

    def delete_token(self, key: str) -> bool:
        """Delete a stored token."""
        return self._storage.delete_token(key)

    def list_keys(self) -> list[str]:
        """List all stored token keys."""
        return self._storage.list_keys()

    def get_storage_type(self) -> str:
        """Get the type of storage backend being used."""
        return self._storage.__class__.__name__
