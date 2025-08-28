"""Utilities module - Shared utilities for logging and error handling."""

from .error_handler import CodeAgentError
from .error_handler import handle_error
from .logger import logger

__all__ = ["logger", "CodeAgentError", "handle_error"]
