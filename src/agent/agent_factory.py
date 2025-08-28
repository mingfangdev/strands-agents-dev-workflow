from strands import Agent

from ..auth.token_resolver import TokenResolver
from ..config.settings import Settings
from ..utils.error_handler import AgentError
from ..utils.error_handler import handle_error
from ..utils.logger import get_logger
from .github_service import GitHubService

logger = get_logger(__name__)


class AgentFactory:
    def __init__(
        self,
        settings: Settings | None = None,
        service: GitHubService | None = None,
        token_resolver: TokenResolver | None = None,
    ):
        self.settings = settings or Settings()
        self.service = service or GitHubService()
        self.token_resolver = token_resolver or TokenResolver()

    async def build(self, model: str | None = None) -> Agent:
        try:
            tools = await self.service.tools()
            agent = Agent(
                system_prompt=(
                    "You are a helpful Code Assistant with access to file operations "
                    "and GitHub integration. You can read/write files, manage repositories, "
                    "create issues, and search for code. Always be helpful and accurate."
                ),
                tools=tools,
                model=model or self.settings.AGENT_MODEL,
            )
            logger.info("Strands agent created successfully")
            return agent
        except Exception as e:
            handle_error(e, context="agent_creation")
            raise AgentError(f"Agent creation failed: {e}") from e
