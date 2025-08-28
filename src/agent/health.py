from typing import Any

from ..auth.token_resolver import TokenResolver
from ..config.settings import Settings
from ..utils.error_handler import handle_error
from ..utils.logger import get_logger
from .github_mcp_client import GitHubMCPClient

logger = get_logger(__name__)


class HealthChecker:
    def __init__(
        self,
        settings: Settings | None = None,
        token_resolver: TokenResolver | None = None,
        client: GitHubMCPClient | None = None,
    ):
        self.settings = settings or Settings()
        self.token_resolver = token_resolver or TokenResolver()
        self.client = client or GitHubMCPClient(self.settings, self.token_resolver)

    async def check(self) -> dict[str, Any]:
        status = {
            "strands": True,
            "settings": True,
            "github_auth": False,
            "github_mcp": False,
            "jira_auth": False,
            "overall": False,
        }

        # Check GitHub authentication and MCP connectivity
        try:
            github_token = await self.token_resolver.get_github_token()
            status["github_auth"] = bool(github_token)
            if github_token:
                try:
                    tools = await self.client.list_tools()
                    status["github_mcp"] = len(tools) > 0
                except Exception:
                    status["github_mcp"] = False
        except Exception as e:
            logger.warning(f"GitHub health check warning: {e}")
            handle_error(e, context="github_health_check")

        # Check Jira authentication
        try:
            jira_token = await self.token_resolver.get_jira_token()
            status["jira_auth"] = bool(jira_token)
        except Exception as e:
            logger.warning(f"Jira health check warning: {e}")
            handle_error(e, context="jira_health_check")

        status["overall"] = status["strands"] and status["settings"]
        return status
