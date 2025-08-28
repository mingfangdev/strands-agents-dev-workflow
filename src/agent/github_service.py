from typing import Any

from ..utils.logger import get_logger
from .github_mcp_client import GitHubMCPClient

logger = get_logger(__name__)


class GitHubService:
    def __init__(self, client: GitHubMCPClient | None = None):
        self.client = client or GitHubMCPClient()

    async def list_repositories(self, username: str, **kwargs) -> dict[str, Any]:
        """List repositories for a user using available GitHub Copilot MCP tools."""
        try:
            if username == "me":
                # For current user, use get_me tool to get user info and then search
                user_info = await self.client.call_tool("get_me", {})
                if user_info.get("success"):
                    result = user_info.get("result", {})
                    # Handle case where result might be a list or dict
                    if isinstance(result, dict):
                        actual_username = result.get("login", "")
                        if actual_username:
                            # Search for user's repositories
                            return await self.client.call_tool(
                                "search_repositories",
                                {"query": f"user:{actual_username}", **kwargs},
                            )
                    elif (
                        isinstance(result, list)
                        and len(result) > 0
                        and isinstance(result[0], dict)
                    ):
                        # Some APIs might return user info as a list
                        actual_username = result[0].get("login", "")
                        if actual_username:
                            return await self.client.call_tool(
                                "search_repositories",
                                {"query": f"user:{actual_username}", **kwargs},
                            )
                # Fallback: try searching without specific user
                return await self.client.call_tool(
                    "search_repositories", {"query": "user:@me", **kwargs}
                )
            else:
                # For other users, search their repositories
                return await self.client.call_tool(
                    "search_repositories", {"query": f"user:{username}", **kwargs}
                )
        except Exception as e:
            logger.error(f"Error in list_repositories: {e}")
            return {"success": False, "error": str(e)}

    async def get_repository_file(
        self, owner: str, repo: str, path: str, **kwargs
    ) -> dict[str, Any]:
        return await self.client.call_tool(
            "get_repository_file",
            {"owner": owner, "repo": repo, "path": path, **kwargs},
        )

    async def create_issue(
        self, owner: str, repo: str, title: str, body: str = "", **kwargs
    ) -> dict[str, Any]:
        return await self.client.call_tool(
            "create_issue",
            {"owner": owner, "repo": repo, "title": title, "body": body, **kwargs},
        )

    async def search_repositories(self, query: str, **kwargs) -> dict[str, Any]:
        return await self.client.call_tool(
            "search_repositories", {"query": query, **kwargs}
        )

    async def tools(self) -> list[Any]:
        return await self.client.all_tools()

    async def close(self) -> None:
        await self.client.close()
