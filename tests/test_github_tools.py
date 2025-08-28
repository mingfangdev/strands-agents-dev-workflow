"""Unit tests for GitHub tools."""

import sys
from pathlib import Path
from unittest.mock import Mock
from unittest.mock import patch

import pytest
import requests

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.agent.tools.github_tools import GitHubMCPClient
from src.agent.tools.github_tools import create_github_issue
from src.agent.tools.github_tools import get_github_file
from src.agent.tools.github_tools import get_github_repo_info
from src.agent.tools.github_tools import list_github_issues
from src.agent.tools.github_tools import list_github_repos
from src.agent.tools.github_tools import search_github_repositories
from src.utils.error_handler import AuthenticationError
from src.utils.error_handler import GitHubAPIError
from src.utils.error_handler import ValidationError


class TestGitHubMCPClient:
    """Test cases for GitHubMCPClient."""

    @pytest.fixture
    def mock_settings(self):
        """Mock settings for testing."""
        with patch("src.agent.tools.github_tools.Settings") as mock:
            mock.GITHUB_MCP_URL = "http://localhost:8000/mcp/"
            mock.get_github_headers.return_value = {
                "Authorization": "Bearer test-token"
            }
            yield mock

    @pytest.fixture
    def client(self, mock_settings):
        """Create client instance for testing."""
        return GitHubMCPClient()

    def test_client_initialization(self, mock_settings):
        """Test client initialization."""
        client = GitHubMCPClient()

        assert client.base_url == "http://localhost:8000/mcp"
        assert "Authorization" in client.headers

    @patch("requests.Session.request")
    def test_make_request_success(self, mock_request, client):
        """Test successful API request."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.content = b'{"result": "success"}'
        mock_response.json.return_value = {"result": "success"}
        mock_request.return_value = mock_response

        result = client._make_request("GET", "test")

        assert result == {"result": "success"}
        mock_request.assert_called_once()

    @patch("requests.Session.request")
    def test_make_request_auth_error(self, mock_request, client):
        """Test authentication error handling."""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_request.return_value = mock_response

        with pytest.raises(AuthenticationError):
            client._make_request("GET", "test")

    @patch("requests.Session.request")
    def test_make_request_rate_limit(self, mock_request, client):
        """Test rate limit error handling."""
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.headers = {"Retry-After": "60"}
        mock_request.return_value = mock_response

        with pytest.raises(GitHubAPIError) as exc_info:
            client._make_request("GET", "test")

        assert "Rate limited" in str(exc_info.value)

    @patch("requests.Session.request")
    def test_make_request_http_error(self, mock_request, client):
        """Test HTTP error handling."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            "Not found"
        )
        mock_request.return_value = mock_response

        with pytest.raises(GitHubAPIError):
            client._make_request("GET", "test")

    @patch("requests.Session.request")
    def test_make_request_network_error(self, mock_request, client):
        """Test network error handling."""
        mock_request.side_effect = requests.exceptions.RequestException("Network error")

        with pytest.raises(GitHubAPIError) as exc_info:
            client._make_request("GET", "test")

        assert "Request failed" in str(exc_info.value)


class TestGitHubTools:
    """Test cases for GitHub tools."""

    @pytest.fixture
    def mock_client(self):
        """Mock GitHub client for testing."""
        with patch("src.agent.tools.github_tools.github_client") as mock:
            yield mock

    def test_create_github_issue_success(self, mock_client):
        """Test successful issue creation."""
        mock_client._make_request.return_value = {
            "number": 123,
            "html_url": "https://github.com/owner/repo/issues/123",
        }

        result = create_github_issue("owner", "repo", "Test Issue", "Test body")

        assert "Successfully created issue #123" in result
        mock_client._make_request.assert_called_once()

    def test_create_github_issue_read_only(self, mock_client):
        """Test issue creation in read-only mode."""
        with patch("src.config.settings.Settings.GITHUB_READ_ONLY", True):
            result = create_github_issue("owner", "repo", "Test Issue")

            assert "[READ-ONLY MODE]" in result
            mock_client._make_request.assert_not_called()

    def test_create_github_issue_invalid_params(self):
        """Test issue creation with invalid parameters."""
        # Invalid owner
        with pytest.raises(ValidationError):
            create_github_issue("", "repo", "title")

        # Invalid title
        with pytest.raises(ValidationError):
            create_github_issue("owner", "repo", "")

        # Title too long
        with pytest.raises(ValidationError):
            create_github_issue("owner", "repo", "x" * 300)

    def test_get_github_file_success(self, mock_client):
        """Test successful file retrieval."""
        import base64

        content = r"Hello, World\!"
        encoded_content = base64.b64encode(content.encode()).decode()

        mock_client._make_request.return_value = {
            "type": "file",
            "content": encoded_content,
        }

        result = get_github_file("owner", "repo", "README.md")

        assert result == content
        mock_client._make_request.assert_called_once()

    def test_get_github_file_not_file(self, mock_client):
        """Test getting file when path is directory."""
        mock_client._make_request.return_value = {"type": "dir"}

        with pytest.raises(GitHubAPIError) as exc_info:
            get_github_file("owner", "repo", "src")

        assert "not a file" in str(exc_info.value)

    def test_get_github_file_invalid_params(self):
        """Test file retrieval with invalid parameters."""
        # Invalid owner
        with pytest.raises(ValidationError):
            get_github_file("", "repo", "file.txt")

        # Invalid path
        with pytest.raises(ValidationError):
            get_github_file("owner", "repo", "")

        # Invalid ref
        with pytest.raises(ValidationError):
            get_github_file("owner", "repo", "file.txt", "")

    def test_list_github_repos_success(self, mock_client):
        """Test successful repository listing."""
        mock_client._make_request.return_value = [
            {
                "name": "test-repo",
                "full_name": "owner/test-repo",
                "description": "Test repository",
                "private": False,
                "html_url": "https://github.com/owner/test-repo",
                "clone_url": "https://github.com/owner/test-repo.git",
                "language": "Python",
                "stargazers_count": 10,
                "forks_count": 5,
                "updated_at": "2023-01-01T00:00:00Z",
                "created_at": "2023-01-01T00:00:00Z",
            }
        ]

        result = list_github_repos("owner")

        assert len(result) == 1
        assert result[0]["name"] == "test-repo"
        assert result[0]["stars"] == 10
        mock_client._make_request.assert_called_once()

    def test_list_github_repos_invalid_params(self):
        """Test repository listing with invalid parameters."""
        # Invalid owner
        with pytest.raises(ValidationError):
            list_github_repos("")

        # Invalid repo_type
        with pytest.raises(ValidationError):
            list_github_repos("owner", repo_type="invalid")

        # Invalid per_page
        with pytest.raises(ValidationError):
            list_github_repos("owner", per_page=0)

        with pytest.raises(ValidationError):
            list_github_repos("owner", per_page=200)

    def test_search_github_repositories_success(self, mock_client):
        """Test successful repository search."""
        mock_client._make_request.return_value = {
            "items": [
                {
                    "name": "test-repo",
                    "full_name": "owner/test-repo",
                    "description": "Test repository",
                    "private": False,
                    "html_url": "https://github.com/owner/test-repo",
                    "clone_url": "https://github.com/owner/test-repo.git",
                    "language": "Python",
                    "stargazers_count": 10,
                    "forks_count": 5,
                    "updated_at": "2023-01-01T00:00:00Z",
                    "created_at": "2023-01-01T00:00:00Z",
                    "score": 1.0,
                }
            ]
        }

        result = search_github_repositories("python")

        assert len(result) == 1
        assert result[0]["name"] == "test-repo"
        assert result[0]["score"] == 1.0
        mock_client._make_request.assert_called_once()

    def test_search_github_repositories_invalid_params(self):
        """Test repository search with invalid parameters."""
        # Invalid query
        with pytest.raises(ValidationError):
            search_github_repositories("")

        # Invalid sort
        with pytest.raises(ValidationError):
            search_github_repositories("python", sort="invalid")

        # Invalid order
        with pytest.raises(ValidationError):
            search_github_repositories("python", order="invalid")

    def test_get_github_repo_info_success(self, mock_client):
        """Test successful repository info retrieval."""
        mock_client._make_request.return_value = {
            "name": "test-repo",
            "full_name": "owner/test-repo",
            "description": "Test repository",
            "private": False,
            "html_url": "https://github.com/owner/test-repo",
            "clone_url": "https://github.com/owner/test-repo.git",
            "ssh_url": "git@github.com:owner/test-repo.git",
            "language": "Python",
            "languages_url": "https://api.github.com/repos/owner/test-repo/languages",
            "stargazers_count": 10,
            "watchers_count": 8,
            "forks_count": 5,
            "open_issues_count": 2,
            "default_branch": "main",
            "created_at": "2023-01-01T00:00:00Z",
            "updated_at": "2023-01-01T00:00:00Z",
            "pushed_at": "2023-01-01T00:00:00Z",
            "size": 1024,
            "has_issues": True,
            "has_projects": False,
            "has_wiki": True,
            "archived": False,
            "disabled": False,
            "license": {"name": "MIT License"},
            "topics": ["python", "testing"],
        }

        result = get_github_repo_info("owner", "test-repo")

        assert result["name"] == "test-repo"
        assert result["license"] == "MIT License"
        assert result["topics"] == ["python", "testing"]
        mock_client._make_request.assert_called_once()

    def test_list_github_issues_success(self, mock_client):
        """Test successful issue listing."""
        mock_client._make_request.return_value = [
            {
                "number": 1,
                "title": "Test Issue",
                "body": "Test description",
                "state": "open",
                "html_url": "https://github.com/owner/repo/issues/1",
                "user": {"login": "testuser"},
                "labels": [{"name": "bug"}],
                "assignees": [],
                "created_at": "2023-01-01T00:00:00Z",
                "updated_at": "2023-01-01T00:00:00Z",
                "comments": 0,
            }
        ]

        result = list_github_issues("owner", "repo")

        assert len(result) == 1
        assert result[0]["number"] == 1
        assert result[0]["title"] == "Test Issue"
        assert result[0]["labels"] == ["bug"]
        mock_client._make_request.assert_called_once()

    def test_list_github_issues_invalid_params(self):
        """Test issue listing with invalid parameters."""
        # Invalid state
        with pytest.raises(ValidationError):
            list_github_issues("owner", "repo", state="invalid")

        # Invalid per_page
        with pytest.raises(ValidationError):
            list_github_issues("owner", "repo", per_page=0)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
