from collections.abc import Callable as TypingCallable
from typing import Any
from typing import cast

from mcp.client.streamable_http import streamablehttp_client
from strands.tools.mcp.mcp_client import MCPClient

from ..auth.token_resolver import TokenResolver
from ..config.settings import Settings
from ..utils.error_handler import AgentError
from ..utils.error_handler import handle_error
from ..utils.logger import get_logger
from .tools.file_tools import delete_file
from .tools.file_tools import file_exists
from .tools.file_tools import get_file_info
from .tools.file_tools import list_files
from .tools.file_tools import read_file
from .tools.file_tools import write_file

logger = get_logger(__name__)


def _extract_result_content(result: Any) -> Any:
    """Best-effort extraction of a "content" field from diverse result objects.

    Keeps return type as Any intentionally because upstream library objects are
    dynamically shaped. Mypy was flagging partial unknowns; explicit Any is fine
    for this dynamic boundary.
    """
    if isinstance(result, dict):
        # dict[str, Any] assumed
        return result.get("content", result)  # type: ignore[no-any-return]
    return getattr(result, "content", result)


def _check_result_status(result: Any) -> str | None:
    if isinstance(result, dict):  # dict[str, Any]
        status = result.get("status")  # type: ignore[assignment]
        return cast("str | None", status)
    return cast("str | None", getattr(result, "status", None))


class GitHubMCPClient:
    def __init__(
        self,
        settings: Settings | None = None,
        token_resolver: TokenResolver | None = None,
    ):
        self.settings = settings or Settings()
        self.token_resolver = token_resolver or TokenResolver()
        self._client: MCPClient | None = None
        self._tools: list[Any] | None = None

    async def ensure_connection(self) -> tuple[MCPClient, list[Any]]:
        if self._client is None or self._tools is None:
            await self._initialize()
        return self._client, self._tools or []  # type: ignore

    async def _initialize(self) -> None:
        try:
            github_token = await self.token_resolver.get_github_token()
            if not github_token:
                raise AgentError("No GitHub token available")
            headers = {
                "Authorization": f"Bearer {github_token}",
                "Content-Type": "application/json",
                "User-Agent": "code-assistant/1.0",
            }
            logger.debug(f"Connecting to GitHub MCP at {self.settings.GITHUB_MCP_URL}")
            self._client = MCPClient(
                lambda: streamablehttp_client(
                    self.settings.GITHUB_MCP_URL, headers=headers
                )
            )
            self._client.__enter__()
            # Retrieve tools locally first so type checker knows it's a concrete list
            tools = cast("list[Any]", self._client.list_tools_sync())
            self._tools = tools
            logger.info(f"Connected to GitHub MCP server with {len(tools)} tools")
        except Exception as e:
            handle_error(e, context="github_mcp_connection")
            raise AgentError(f"GitHub MCP connection failed: {e}") from e

    async def call_tool(
        self, tool_name: str, arguments: dict[str, Any]
    ) -> dict[str, Any]:
        client, _ = await self.ensure_connection()
        try:
            logger.debug(f"Calling GitHub tool: {tool_name} args={arguments}")
            result: Any = client.call_tool_sync(
                tool_use_id="tool-123", name=tool_name, arguments=arguments
            )
            if _check_result_status(result) == "error":
                content = _extract_result_content(result)
                raise AgentError(f"GitHub tool {tool_name} failed: {content}")
            return {
                "success": True,
                "result": _extract_result_content(result),
                "tool": tool_name,
            }
        except Exception as e:
            handle_error(e, context=f"github_tool_{tool_name}")
            return {
                "success": False,
                "error": f"Error calling GitHub tool {tool_name}: {e}",
                "tool": tool_name,
            }

    async def list_tools(self) -> list[Any]:
        _, tools = await self.ensure_connection()
        return tools

    async def aggregated_file_tools(self) -> list[TypingCallable[..., Any]]:
        # File tool functions are dynamic; treat them as Callables returning Any.
        return [  # type: ignore[list-item]
            read_file,
            write_file,
            list_files,
            delete_file,
            file_exists,
            get_file_info,
        ]

    async def all_tools(self) -> list[Any]:
        base: list[Any] = list(await self.aggregated_file_tools())
        _, gh = await self.ensure_connection()
        return base + list(gh)

    async def close(self) -> None:
        if self._client:
            try:
                self._client.__exit__(None, None, None)  # type: ignore
            except Exception as e:
                logger.warning(f"Error closing MCP connection: {e}")
            finally:
                self._client = None
                self._tools = None
