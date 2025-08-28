import asyncio
import sys
from io import StringIO
from typing import Any

from botocore.exceptions import NoCredentialsError  # type: ignore[import-not-found]
from botocore.exceptions import ProfileNotFound  # type: ignore[import-not-found]

try:
    from strands import Agent  # type: ignore
except Exception:  # pragma: no cover
    # Fallback if strands not available
    class Agent:  # type: ignore[no-redef]
        def __init__(self, **kwargs):
            pass


from ..utils.error_handler import handle_error
from ..utils.logger import get_logger
from .agent_factory import AgentFactory

logger = get_logger(__name__)


class RequestProcessor:
    def __init__(self, factory: AgentFactory | None = None):
        self.factory = factory or AgentFactory()
        self._agent: Agent | None = None

    async def ensure_agent(self, model: str | None = None):
        if self._agent is None:
            self._agent = await self.factory.build(model)
        return self._agent

    async def process(
        self, user_input: str, model: str | None = None
    ) -> dict[str, Any]:
        try:
            agent = await self.ensure_agent(model)

            # Capture stdout to prevent duplicate output
            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                response = agent(user_input)
            finally:
                # Restore stdout
                sys.stdout = old_stdout

            return {
                "success": True,
                "response": str(response),
                "metadata": {"model": model},
            }
        except NoCredentialsError:
            error_msg = (
                "🔑 AWS credentials not found\n\n"
                "🔧 Quick fix:\n"
                "   Run: aws sso login --profile wealth-dev-au\n"
                "   Or set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY\n\n"
                "💡 Need help? Check the README for setup instructions"
            )
            logger.error("AWS credentials missing")
            return {"success": False, "error": error_msg}
        except ProfileNotFound as e:
            error_msg = (
                f"🔍 AWS profile '{e.profile}' not found\n\n"
                "🔧 Quick fix:\n"
                "   Run: aws sso login --profile wealth-dev-au\n"
                "   Or check: aws configure list-profiles\n\n"
                "💡 Need help? Check the README for setup instructions"
            )
            logger.error(f"AWS profile not found: {e.profile}")
            return {"success": False, "error": error_msg}
        except Exception as e:
            # Check if it's an AWS-related error
            error_str = str(e).lower()
            if "credentials" in error_str or "aws" in error_str:
                error_msg = (
                    f"⚙️  AWS configuration issue\n\n"
                    f"Details: {str(e)}\n"
                    "🔧 Quick fix:\n"
                    "   Run: aws sso login --profile wealth-dev-au\n"
                    "   Or check: aws sts get-caller-identity\n\n"
                    "💡 Need help? Check the README for setup instructions"
                )
                logger.error(f"AWS configuration error: {e}")
                return {"success": False, "error": error_msg}

            handle_error(e, context="process_request")
            return {"success": False, "error": f"❌ Unexpected error: {e}"}


def quick_process(prompt: str, model: str | None = None) -> dict[str, Any]:
    processor = RequestProcessor()
    return asyncio.run(processor.process(prompt, model))
