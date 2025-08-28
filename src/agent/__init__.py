"""Agent module - Core agent functionality and tools."""

from .code_agent import CodeAssistantAgent
from .code_agent import create_code_assistant

# Alias for backward compatibility
CodeAgent = CodeAssistantAgent

__all__ = ["CodeAgent", "CodeAssistantAgent", "create_code_assistant"]
