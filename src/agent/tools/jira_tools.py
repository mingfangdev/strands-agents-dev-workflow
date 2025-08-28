"""Jira operation tools for the Code Agent using Strands Agents."""

import asyncio
from typing import Any

try:
    from strands import tool  # type: ignore
except Exception:  # pragma: no cover
    # Type-safe fallback decorator
    def tool(func=None, **_kwargs):  # type: ignore[misc]
        def decorator(f):
            return f

        if func is None:
            return decorator
        return decorator(func)


from ...auth.token_resolver import TokenResolver
from ...config.settings import Settings
from ...utils.error_handler import AgentError
from ...utils.logger import get_logger
from ..jira_api_client import JiraAPIClient

logger = get_logger(__name__)


def _get_jira_client() -> JiraAPIClient:
    """Helper function to create a Jira client instance."""
    settings = Settings()
    token_resolver = TokenResolver()
    return JiraAPIClient(settings, token_resolver)


def _run_async(coroutine):
    """Helper to run async functions in sync context."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we're already in an event loop, create a new one
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(asyncio.run, coroutine)
                return future.result()
        else:
            return loop.run_until_complete(coroutine)
    except RuntimeError:
        # No event loop exists, create a new one
        return asyncio.run(coroutine)


@tool
def get_jira_issue(issue_key: str) -> dict[str, Any]:
    """
    Get details of a specific Jira issue.

    Args:
        issue_key: The Jira issue key (e.g., "WAF-900")

    Returns:
        Dictionary containing issue details including summary, status, assignee, description, and comments

    Raises:
        AgentError: If issue cannot be retrieved or authentication fails
    """
    try:
        client = _get_jira_client()
        logger.info(f"Retrieving Jira issue: {issue_key}")

        issue = _run_async(client.get_issue(issue_key))
        return issue

    except Exception as e:
        logger.error(f"Failed to get Jira issue {issue_key}: {str(e)}")
        raise AgentError(f"Failed to retrieve issue {issue_key}: {str(e)}") from e


@tool
def search_jira_issues(
    jql: str, max_results: int = 50, expand: str | None = None
) -> dict[str, Any]:
    """
    Search for Jira issues using JQL (Jira Query Language).

    Args:
        jql: JQL query string (e.g., "assignee = currentUser() AND status = 'In Progress'")
        max_results: Maximum number of issues to return (default: 50)
        expand: Comma-separated list of fields to expand (default: none)

    Returns:
        Dictionary containing search results with issues list and metadata

    Raises:
        AgentError: If search fails or authentication fails
    """
    try:
        client = _get_jira_client()
        logger.info(f"Searching Jira issues with JQL: {jql}")

        results = _run_async(
            client.search_issues(
                jql, start_at=0, max_results=max_results, expand=expand
            )
        )
        return results

    except Exception as e:
        logger.error(f"Failed to search Jira issues: {str(e)}")
        raise AgentError(f"Failed to search issues: {str(e)}") from e


@tool
def create_jira_issue(
    project_key: str,
    summary: str,
    description: str | None = None,
    issue_type: str = "Task",
    priority: str | None = None,
    assignee: str | None = None,
    labels: list[str] | None = None,
) -> dict[str, Any]:
    """
    Create a new Jira issue.

    Args:
        project_key: Project key (e.g., "WAF")
        summary: Issue summary/title
        description: Issue description (optional)
        issue_type: Issue type (default: "Task")
        priority: Issue priority (optional)
        assignee: Assignee username or email (optional)
        labels: List of labels to add (optional)

    Returns:
        Dictionary containing created issue details including key and URL

    Raises:
        AgentError: If issue creation fails or authentication fails
    """
    try:
        client = _get_jira_client()
        logger.info(f"Creating Jira issue in project {project_key}: {summary}")

        # Build issue data
        issue_data = {
            "fields": {
                "project": {"key": project_key},
                "summary": summary,
                "issuetype": {"name": issue_type},
            }
        }

        # Add optional fields
        if description:
            issue_data["fields"]["description"] = {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description}],
                    }
                ],
            }

        if priority:
            issue_data["fields"]["priority"] = {"name": priority}

        if assignee:
            issue_data["fields"]["assignee"] = {"accountId": assignee}

        if labels:
            issue_data["fields"]["labels"] = labels

        result = _run_async(client.create_issue(issue_data))
        return result

    except Exception as e:
        logger.error(f"Failed to create Jira issue: {str(e)}")
        raise AgentError(f"Failed to create issue: {str(e)}") from e


@tool
def update_jira_issue(
    issue_key: str,
    summary: str | None = None,
    description: str | None = None,
    assignee: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    labels: list[str] | None = None,
) -> dict[str, Any]:
    """
    Update an existing Jira issue.

    Args:
        issue_key: The Jira issue key (e.g., "WAF-900")
        summary: New summary/title (optional)
        description: New description (optional)
        assignee: New assignee username or email (optional)
        status: New status (optional)
        priority: New priority (optional)
        labels: New labels list (optional)

    Returns:
        Dictionary containing update result

    Raises:
        AgentError: If issue update fails or authentication fails
    """
    try:
        client = _get_jira_client()
        logger.info(f"Updating Jira issue: {issue_key}")

        # Build update data
        update_data: dict[str, Any] = {"fields": {}}

        if summary:
            update_data["fields"]["summary"] = summary

        if description:
            update_data["fields"]["description"] = {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description}],
                    }
                ],
            }

        if assignee:
            update_data["fields"]["assignee"] = {"accountId": assignee}

        if priority:
            update_data["fields"]["priority"] = {"name": priority}

        if labels:
            update_data["fields"]["labels"] = labels

        # Handle status transitions separately if needed
        if status:
            # This would require transition logic - for now, just log
            logger.warning(f"Status transitions not yet implemented for {issue_key}")

        _run_async(client.update_issue(issue_key, update_data))

        return {
            "success": True,
            "issue_key": issue_key,
            "updated_fields": list(update_data["fields"].keys()),
        }

    except Exception as e:
        logger.error(f"Failed to update Jira issue {issue_key}: {str(e)}")
        raise AgentError(f"Failed to update issue {issue_key}: {str(e)}") from e


@tool
def add_jira_comment(issue_key: str, comment_text: str) -> dict[str, Any]:
    """
    Add a comment to a Jira issue.

    Args:
        issue_key: The Jira issue key (e.g., "WAF-900")
        comment_text: The comment text to add

    Returns:
        Dictionary containing comment details including ID and creation info

    Raises:
        AgentError: If comment addition fails or authentication fails
    """
    try:
        client = _get_jira_client()
        logger.info(f"Adding comment to Jira issue: {issue_key}")

        result = _run_async(client.add_comment(issue_key, comment_text))
        return result

    except Exception as e:
        logger.error(f"Failed to add comment to Jira issue {issue_key}: {str(e)}")
        raise AgentError(f"Failed to add comment to issue {issue_key}: {str(e)}") from e


@tool
def get_jira_projects() -> dict[str, Any]:
    """
    Get list of accessible Jira projects.

    Returns:
        Dictionary containing list of projects with basic information

    Raises:
        AgentError: If projects retrieval fails or authentication fails
    """
    try:
        client = _get_jira_client()
        logger.info("Retrieving Jira projects list")

        projects = _run_async(client.get_projects())
        return projects

    except Exception as e:
        logger.error(f"Failed to get Jira projects: {str(e)}")
        raise AgentError(f"Failed to retrieve projects: {str(e)}") from e


@tool
def get_my_jira_issues(
    status_filter: str | None = None, max_results: int = 20
) -> dict[str, Any]:
    """
    Get Jira issues assigned to the current user.

    Args:
        status_filter: Filter by status (e.g., "In Progress", "To Do") (optional)
        max_results: Maximum number of issues to return (default: 20)

    Returns:
        Dictionary containing list of assigned issues

    Raises:
        AgentError: If issue retrieval fails or authentication fails
    """
    try:
        # Build JQL for current user's issues
        jql = "assignee = currentUser()"

        if status_filter:
            jql += f" AND status = '{status_filter}'"

        jql += " ORDER BY updated DESC"

        logger.info(f"Getting my Jira issues with filter: {jql}")
        # Direct function call to avoid type issues
        client = _get_jira_client()
        logger.info(f"Searching Jira issues with JQL: {jql}")
        results = _run_async(
            client.search_issues(jql, start_at=0, max_results=max_results, expand=None)
        )
        return results

    except Exception as e:
        logger.error(f"Failed to get my Jira issues: {str(e)}")
        raise AgentError(f"Failed to retrieve my issues: {str(e)}") from e


@tool
def view_jira_service_desk_queue(
    project_key: str, queue_id: str | None = None
) -> dict[str, Any]:
    """
    View Jira Service Desk queue for a project.

    Args:
        project_key: Service desk project key (e.g., "WAFJSM")
        queue_id: Specific queue ID (optional, shows all queues if not specified)

    Returns:
        Dictionary containing queue information and requests

    Raises:
        AgentError: If queue access fails or authentication fails
    """
    try:
        # For service desk, we search for requests in the project
        jql = f"project = {project_key}"

        if queue_id:
            # Add queue-specific filtering if supported
            logger.info(
                f"Viewing service desk queue {queue_id} for project {project_key}"
            )
            # This might need specific Service Desk API calls
        else:
            logger.info(f"Viewing all service desk requests for project {project_key}")

        jql += " ORDER BY created DESC"

        # Direct function call to avoid type issues
        client = _get_jira_client()
        logger.info(f"Searching Jira issues with JQL: {jql}")
        results = _run_async(
            client.search_issues(jql, start_at=0, max_results=50, expand=None)
        )
        return results

    except Exception as e:
        logger.error(f"Failed to view service desk queue: {str(e)}")
        raise AgentError(f"Failed to access service desk queue: {str(e)}") from e
