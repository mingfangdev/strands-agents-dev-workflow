"""Logging configuration for the Code Agent."""

import logging
import sys
from pathlib import Path

from ..config.settings import Settings


class CodeAgentLogger:
    """Custom logger for Code Agent with structured logging."""

    def __init__(self, name: str = "CodeAgent", log_file: str | None = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, Settings.LOG_LEVEL.upper()))

        # Avoid duplicate handlers
        if not self.logger.handlers:
            self._setup_handlers(log_file)

    def _setup_handlers(self, log_file: str | None = None):
        """Set up logging handlers."""
        formatter = logging.Formatter(Settings.LOG_FORMAT)

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, Settings.LOG_LEVEL.upper()))
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # File handler (optional)
        if log_file:
            log_path = Path(log_file).parent
            log_path.mkdir(parents=True, exist_ok=True)

            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def log_tool_call(
        self,
        tool_name: str,
        args: dict,
        result: str | None = None,
        error: str | None = None,
    ):
        """Log a tool call with structured data."""
        if error:
            self.logger.error(
                f"Tool '{tool_name}' failed - Args: {args} - Error: {error}"
            )
        else:
            self.logger.info(
                f"Tool '{tool_name}' called - Args: {args} - Success: {bool(result)}"
            )

    def log_agent_response(
        self, prompt: str, response: str, tokens_used: int | None = None
    ):
        """Log agent interaction."""
        self.logger.info(
            f"Agent Response - Prompt length: {len(prompt)} chars - Response length: {len(response)} chars"
        )
        if tokens_used:
            self.logger.info(f"Tokens used: {tokens_used}")

    def log_github_api_call(
        self, method: str, url: str, status_code: int, response_time: float
    ):
        """Log GitHub API call metrics."""
        self.logger.info(
            f"GitHub API - {method} {url} - Status: {status_code} - Time: {response_time:.2f}s"
        )

    def log_file_operation(
        self, operation: str, file_path: str, success: bool, size: int | None = None
    ):
        """Log file operation."""
        status = "SUCCESS" if success else "FAILED"
        size_info = f" - Size: {size} bytes" if size else ""
        self.logger.info(f"File {operation} - {file_path} - {status}{size_info}")

    def log_security_event(self, event_type: str, details: str, severity: str = "INFO"):
        """Log security-related events."""
        level = getattr(logging, severity.upper())
        self.logger.log(level, f"SECURITY - {event_type}: {details}")

    def __getattr__(self, name):
        """Delegate attribute access to the underlying logger."""
        return getattr(self.logger, name)


# Global logger instance
logger = CodeAgentLogger()


def get_logger(name: str | None = None) -> logging.Logger:
    """Get a logger instance with the specified name."""
    if name:
        return logging.getLogger(name)
    return logger.logger


def setup_logging(log_level: str = "INFO", log_file: str | None = None):
    """Setup logging configuration."""
    global logger
    logger = CodeAgentLogger(log_file=log_file)
    logging.getLogger().setLevel(getattr(logging, log_level.upper()))


# Convenience functions
def log_tool_call(
    tool_name: str, args: dict, result: str | None = None, error: str | None = None
):
    """Global function to log tool calls."""
    logger.log_tool_call(tool_name, args, result, error)


def log_agent_response(prompt: str, response: str, tokens_used: int | None = None):
    """Global function to log agent responses."""
    logger.log_agent_response(prompt, response, tokens_used)


def log_github_api_call(method: str, url: str, status_code: int, response_time: float):
    """Global function to log GitHub API calls."""
    logger.log_github_api_call(method, url, status_code, response_time)


def log_file_operation(
    operation: str, file_path: str, success: bool, size: int | None = None
):
    """Global function to log file operations."""
    logger.log_file_operation(operation, file_path, success, size)


def log_security_event(event_type: str, details: str, severity: str = "INFO"):
    """Global function to log security events."""
    logger.log_security_event(event_type, details, severity)
