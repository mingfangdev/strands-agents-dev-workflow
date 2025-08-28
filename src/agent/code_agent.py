from typing import Any

from ..utils.logger import get_logger
from .agent_factory import AgentFactory
from .github_service import GitHubService
from .health import HealthChecker
from .request_processor import RequestProcessor
from .request_processor import quick_process as rp_quick_process

logger = get_logger(__name__)


class CodeAssistantAgent:
    def __init__(self, model: str | None = None):
        self.model = model
        self._service = GitHubService()
        self._github_service = self._service  # Backward compatibility alias
        self._factory = AgentFactory(service=self._service)
        self._processor = RequestProcessor(self._factory)
        self._health = HealthChecker()

        logger.info("CodeAssistantAgent initialized")

    # GitHub operations (maintained for backward compatibility)
    async def list_repositories(self, username: str, **kwargs) -> dict[str, Any]:
        return await self._github_service.list_repositories(username, **kwargs)

    async def get_repository_file(
        self, owner: str, repo: str, path: str, **kwargs
    ) -> dict[str, Any]:
        return await self._github_service.get_repository_file(
            owner, repo, path, **kwargs
        )

    async def create_github_issue(
        self, owner: str, repo: str, title: str, body: str = "", **kwargs
    ) -> dict[str, Any]:
        return await self._github_service.create_issue(
            owner, repo, title, body, **kwargs
        )

    async def search_repositories(self, query: str, **kwargs) -> dict[str, Any]:
        return await self._github_service.search_repositories(query, **kwargs)

    # Agent operations
    async def get_agent(self):
        """Get the Strands agent instance with all tools available."""
        return await self._processor.ensure_agent(self.model)

    async def process_request(self, user_input: str) -> dict[str, Any]:
        """Process a user request using the request processor."""
        return await self._processor.process(user_input, self.model)

    async def chat(self, message: str) -> str:
        """Direct chat interface using Strands agent with tools."""
        try:
            # Get the Strands agent from the processor and use it to process the message
            agent = await self._processor.ensure_agent(self.model)
            response = agent(message)
            return str(response)
        except Exception as e:
            logger.error(f"Chat processing failed: {str(e)}")
            return f"Error processing request: {str(e)}"

    async def health_check(self) -> dict[str, Any]:
        """Perform health check of all services."""
        return await self._health.check()


def create_code_assistant(model: str | None = None) -> CodeAssistantAgent:
    """Factory function to create a CodeAssistantAgent."""
    return CodeAssistantAgent(model=model)


def quick_process(prompt: str, model: str | None = None) -> dict[str, Any]:
    """Quick processing function for simple requests."""
    return rp_quick_process(prompt, model)
