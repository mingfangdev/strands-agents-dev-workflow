"""Direct Jira REST API client using OAuth tokens."""

from typing import Any

import requests

from ..auth.token_resolver import TokenResolver
from ..config.settings import Settings
from ..utils.error_handler import AgentError
from ..utils.error_handler import handle_error
from ..utils.logger import get_logger

logger = get_logger(__name__)


class JiraAPIClient:
    """Direct Jira REST API client for authenticated operations."""

    def __init__(
        self,
        settings: Settings | None = None,
        token_resolver: TokenResolver | None = None,
    ):
        self.settings = settings or Settings()
        self.token_resolver = token_resolver or TokenResolver()
        self._cloud_id: str | None = None
        self._site_url: str | None = None

    async def _get_auth_headers(self) -> dict[str, str]:
        """Get authentication headers with OAuth token."""
        jira_token = await self.token_resolver.get_jira_token()
        if not jira_token:
            raise AgentError("No Jira token available")

        return {
            "Authorization": f"Bearer {jira_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "code-assistant/1.0",
        }

    async def _get_cloud_info(self) -> tuple[str, str]:
        """Get cloud ID and site URL, caching the result."""
        if self._cloud_id and self._site_url:
            return self._cloud_id, self._site_url

        # Check if cloud ID is configured
        if self.settings.JIRA_CLOUD_ID:
            self._cloud_id = self.settings.JIRA_CLOUD_ID
            # Get site URL from accessible resources
            headers = await self._get_auth_headers()
            response = requests.get(
                f"{self.settings.JIRA_BASE_URL}/oauth/token/accessible-resources",
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            resources = response.json()

            for resource in resources:
                if resource.get("id") == self._cloud_id:
                    self._site_url = resource.get("url", "").rstrip("/")
                    break
        else:
            # Auto-discover cloud ID and site URL
            headers = await self._get_auth_headers()
            response = requests.get(
                f"{self.settings.JIRA_BASE_URL}/oauth/token/accessible-resources",
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            resources = response.json()

            if not resources:
                raise AgentError("No accessible Jira sites found")

            # Use the first accessible site
            resource = resources[0]
            self._cloud_id = resource.get("id")
            self._site_url = resource.get("url", "").rstrip("/")

        if not self._cloud_id or not self._site_url:
            raise AgentError("Failed to determine Jira cloud ID and site URL")

        logger.info(f"Using Jira site: {self._site_url} (cloud_id: {self._cloud_id})")
        return self._cloud_id, self._site_url

    async def _make_request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make authenticated request to Jira API."""
        try:
            cloud_id, site_url = await self._get_cloud_info()
            headers = await self._get_auth_headers()

            # Use the correct OAuth 2.0 (3LO) URL pattern with api.atlassian.com
            url = f"{self.settings.JIRA_BASE_URL}/ex/jira/{cloud_id}/rest/api/3/{endpoint.lstrip('/')}"

            logger.debug(f"Jira API {method} {url}")

            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=data,
                timeout=30,
            )
            response.raise_for_status()

            if response.status_code == 204:  # No content
                return {"success": True}

            return response.json()

        except requests.exceptions.RequestException as e:
            handle_error(e, context=f"jira_api_{method}_{endpoint}")
            raise AgentError(f"Jira API request failed: {e}") from e

    # Issue Operations
    async def get_issue(
        self, issue_key: str, expand: str | None = None
    ) -> dict[str, Any]:
        """Get issue details by key."""
        params = {}
        if expand:
            params["expand"] = expand
        return await self._make_request("GET", f"issue/{issue_key}", params=params)

    async def search_issues(
        self,
        jql: str,
        start_at: int = 0,
        max_results: int = 50,
        expand: str | None = None,
    ) -> dict[str, Any]:
        """Search issues using JQL."""
        params = {
            "jql": jql,
            "startAt": start_at,
            "maxResults": max_results,
        }
        if expand:
            params["expand"] = expand
        return await self._make_request("GET", "search", params=params)

    async def create_issue(self, issue_data: dict[str, Any]) -> dict[str, Any]:
        """Create a new issue."""
        return await self._make_request("POST", "issue", data=issue_data)

    async def update_issue(
        self, issue_key: str, update_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Update an existing issue."""
        return await self._make_request("PUT", f"issue/{issue_key}", data=update_data)

    async def add_comment(self, issue_key: str, comment_body: str) -> dict[str, Any]:
        """Add comment to an issue."""
        comment_data = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": comment_body}],
                    }
                ],
            }
        }
        return await self._make_request(
            "POST", f"issue/{issue_key}/comment", data=comment_data
        )

    async def transition_issue(
        self, issue_key: str, transition_id: str
    ) -> dict[str, Any]:
        """Transition issue to different status."""
        transition_data = {"transition": {"id": transition_id}}
        return await self._make_request(
            "POST", f"issue/{issue_key}/transitions", data=transition_data
        )

    # Project Operations
    async def get_projects(self, recent: bool = False) -> dict[str, Any]:
        """Get accessible projects."""
        # API call without recent parameter to avoid 400 errors
        projects_list = await self._make_request("GET", "project")

        # The API returns a list directly, wrap it in the expected format
        if isinstance(projects_list, list):
            return {"values": projects_list}
        return projects_list

    async def get_project(self, project_key: str) -> dict[str, Any]:
        """Get project details."""
        return await self._make_request("GET", f"project/{project_key}")

    # Service Desk Operations (if available)
    async def get_service_desk_projects(self) -> dict[str, Any]:
        """Get service desk projects."""
        # Use service desk API endpoint with correct OAuth URL pattern
        cloud_id, site_url = await self._get_cloud_info()
        headers = await self._get_auth_headers()

        url = f"{self.settings.JIRA_BASE_URL}/ex/jira/{cloud_id}/rest/servicedeskapi/servicedesk"

        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.warning(f"Service desk API not available: {e}")
            return {"values": []}

    async def get_service_desk_queues(self, service_desk_id: str) -> dict[str, Any]:
        """Get queues for a service desk."""
        cloud_id, site_url = await self._get_cloud_info()
        headers = await self._get_auth_headers()

        url = f"{self.settings.JIRA_BASE_URL}/ex/jira/{cloud_id}/rest/servicedeskapi/servicedesk/{service_desk_id}/queue"

        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.warning(f"Service desk queues not available: {e}")
            return {"values": []}
