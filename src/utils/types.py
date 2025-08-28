"""Type definitions for Bedrock Converse API responses."""

from typing import Any
from typing import TypedDict
from typing import Union


class ContentBlockDelta(TypedDict):
    """Content block delta in streaming response."""

    delta: dict[str, str]  # {"text": "partial content"}
    contentBlockIndex: int


class ContentBlockDeltaEvent(TypedDict):
    """Content block delta event."""

    contentBlockDelta: ContentBlockDelta


class MessageStart(TypedDict):
    """Message start event."""

    role: str  # "assistant"


class MessageStartEvent(TypedDict):
    """Message start event."""

    messageStart: MessageStart


class ContentBlockStop(TypedDict):
    """Content block stop event."""

    contentBlockIndex: int


class ContentBlockStopEvent(TypedDict):
    """Content block stop event."""

    contentBlockStop: ContentBlockStop


class MessageStop(TypedDict):
    """Message stop event."""

    stopReason: str  # "end_turn"


class MessageStopEvent(TypedDict):
    """Message stop event."""

    messageStop: MessageStop


class Usage(TypedDict):
    """Token usage information."""

    inputTokens: int
    outputTokens: int
    totalTokens: int


class Metrics(TypedDict):
    """Response metrics."""

    latencyMs: int


class Metadata(TypedDict):
    """Response metadata."""

    usage: Usage
    metrics: Metrics


class MetadataEvent(TypedDict):
    """Metadata event."""

    metadata: Metadata


# Union type for all possible streaming events
BedrockStreamEvent = Union[
    ContentBlockDeltaEvent,
    MessageStartEvent,
    ContentBlockStopEvent,
    MessageStopEvent,
    MetadataEvent,
]


class BedrockMessage(TypedDict):
    """Bedrock message format."""

    role: str  # "user" or "assistant"
    content: list[dict[str, str]]  # [{"text": "message content"}]


class BedrockConverseRequest(TypedDict):
    """Bedrock Converse API request."""

    messages: list[BedrockMessage]


class AgentResponse(TypedDict):
    """Standardized agent response."""

    success: bool
    response: str
    metadata: dict[str, Any] | None
    error: str | None
