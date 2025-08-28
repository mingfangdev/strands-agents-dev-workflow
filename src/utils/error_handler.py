"""Error handling utilities for the Code Agent."""

import traceback
from functools import wraps
from typing import Any

from ..config.settings import Settings
from .logger import log_security_event
from .logger import logger


class CodeAgentError(Exception):
    """Base exception class for Code Agent errors."""

    def __init__(
        self,
        message: str,
        error_code: str | None = None,
        details: dict[str, Any] | None = None,
    ):
        self.message = message
        self.error_code = error_code or "UNKNOWN_ERROR"
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> dict[str, Any]:
        """Convert error to dictionary for logging/API responses."""
        return {
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details,
            "type": self.__class__.__name__,
        }


class FileOperationError(CodeAgentError):
    """Exception raised for file operation errors."""

    def __init__(
        self, message: str, file_path: str | None = None, operation: str | None = None
    ):
        self.file_path = file_path
        self.operation = operation
        details = {"file_path": file_path, "operation": operation}
        super().__init__(message, "FILE_OPERATION_ERROR", details)


class GitHubAPIError(CodeAgentError):
    """Exception raised for GitHub API errors."""

    def __init__(
        self, message: str, status_code: int | None = None, url: str | None = None
    ):
        self.status_code = status_code
        self.url = url
        details = {"status_code": status_code, "url": url}
        super().__init__(message, "GITHUB_API_ERROR", details)


class AuthenticationError(CodeAgentError):
    """Exception raised for authentication errors."""

    def __init__(self, message: str, auth_type: str | None = None):
        self.auth_type = auth_type
        details = {"auth_type": auth_type}
        super().__init__(message, "AUTHENTICATION_ERROR", details)
        # Log security event for authentication failures
        log_security_event("AUTHENTICATION_FAILURE", message, "WARNING")


class ValidationError(CodeAgentError):
    """Exception raised for validation errors."""

    def __init__(self, message: str, field: str | None = None, value: Any = None):
        self.field = field
        self.value = value
        details = {"field": field, "value": str(value) if value is not None else None}
        super().__init__(message, "VALIDATION_ERROR", details)


class ConfigurationError(CodeAgentError):
    """Exception raised for configuration errors."""

    def __init__(self, message: str, setting: str | None = None):
        self.setting = setting
        details = {"setting": setting}
        super().__init__(message, "CONFIGURATION_ERROR", details)


class SecurityError(CodeAgentError):
    """Exception raised for security-related errors."""

    def __init__(self, message: str, security_issue: str | None = None):
        self.security_issue = security_issue
        details = {"security_issue": security_issue}
        super().__init__(message, "SECURITY_ERROR", details)
        # Always log security errors
        log_security_event("SECURITY_ERROR", message, "ERROR")


# Alias for compatibility
AgentError = CodeAgentError


def handle_error(error: Exception, context: str | None = None) -> dict[str, Any]:
    """
    Handle and log errors, returning structured error information.

    Args:
        error: The exception to handle
        context: Additional context about where the error occurred

    Returns:
        Dictionary containing error information
    """
    redacted = Settings.LOG_LEVEL in ("WARNING", "ERROR", "CRITICAL")
    msg = str(error)
    if "ExpiredToken" in msg or "ExpiredTokenException" in msg:
        msg = "AWS credentials expired. Run 'aws sso login --profile wealth-dev-au' or refresh AWS_* env vars."
    error_info = {
        "success": False,
        "error_type": type(error).__name__,
        "message": msg,
        "error": msg if redacted else str(error),
        "context": context,
        "traceback": None if redacted else traceback.format_exc(),
    }

    if isinstance(error, CodeAgentError):
        error_info.update(error.to_dict())

    # Log the error
    if isinstance(error, SecurityError):
        logger.error(f"Security error in {context}: {error}", exc_info=True)
    elif isinstance(error, AuthenticationError):
        logger.warning(f"Authentication error in {context}: {error}")
    elif isinstance(error, CodeAgentError):
        logger.error(f"Code Agent error in {context}: {error}")
    else:
        logger.error(f"Unexpected error in {context}: {error}", exc_info=True)

    return error_info


def safe_execute(func):
    """
    Decorator to safely execute functions and handle errors.

    Returns a result dictionary with success/error information.
    - If the wrapped function already returns a mapping that includes a
      'success' key, that value is passed through unchanged.
    - On exceptions, a structured error is returned and an 'error' key is
      included for compatibility with callers/tests that check for it.
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
            # Pass-through if function already returned the standard shape
            if isinstance(result, dict) and "success" in result:
                return result
            return {
                "success": True,
                "result": result,
                "error": None,
            }
        except Exception as e:
            error_info = handle_error(e, f"{func.__name__}")
            return error_info

    return wrapper


def validate_file_path(file_path: str, allowed_extensions: list | None = None) -> None:
    """
    Validate file path for security and format requirements.

    Args:
        file_path: The file path to validate
        allowed_extensions: List of allowed file extensions

    Raises:
        ValidationError: If file path is invalid
        SecurityError: If file path poses security risk
    """
    if not file_path:
        raise ValidationError("File path cannot be empty", field="file_path")

    # Check for path traversal attempts (allow absolute paths but forbid traversal)
    if ".." in file_path:
        raise SecurityError(
            "Path traversal detected in file path", security_issue="path_traversal"
        )

    # Check file extension if specified
    if allowed_extensions:
        file_ext = "." + file_path.split(".")[-1].lower() if "." in file_path else ""
        if file_ext not in allowed_extensions:
            raise ValidationError(
                f"File extension '{file_ext}' not allowed. Allowed: {allowed_extensions}",
                field="file_extension",
                value=file_ext,
            )


def validate_github_params(owner: str, repo: str) -> None:
    """
    Validate GitHub repository parameters.

    Args:
        owner: Repository owner
        repo: Repository name

    Raises:
        ValidationError: If parameters are invalid
    """
    if not owner or not isinstance(owner, str):
        raise ValidationError(
            "GitHub owner must be a non-empty string", field="owner", value=owner
        )

    if not repo or not isinstance(repo, str):
        raise ValidationError(
            "GitHub repo must be a non-empty string", field="repo", value=repo
        )

    # Check for potentially malicious characters
    forbidden_chars = ["<", ">", '"', "'", "&", ";", "|"]
    for char in forbidden_chars:
        if char in owner or char in repo:
            raise SecurityError(f"Forbidden character '{char}' in GitHub parameters")


def retry_on_failure(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """
    Decorator to retry function execution on failure.

    Args:
        max_retries: Maximum number of retries
        delay: Initial delay between retries in seconds
        backoff: Backoff multiplier for delay
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception: Exception | None = None
            current_delay = delay

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries:
                        logger.warning(
                            f"Attempt {attempt + 1} failed for {func.__name__}, retrying in {current_delay}s: {e}"
                        )
                        import time

                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"All {max_retries + 1} attempts failed for {func.__name__}"
                        )

            if last_exception:
                raise last_exception
            else:
                raise RuntimeError(
                    f"Function {func.__name__} failed with no exception recorded"
                )

        return wrapper

    return decorator
