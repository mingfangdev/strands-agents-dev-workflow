"""Tests for GitHub repository management tools."""

from unittest.mock import Mock
from unittest.mock import patch

import pytest

from src.agent.tools.github_tools import GitHubAPIError
from src.agent.tools.github_tools import ValidationError
from src.agent.tools.github_tools import cleanup_temp_directory
from src.agent.tools.github_tools import clone_github_repo_to_temp
from src.agent.tools.github_tools import download_github_repo_archive
from src.agent.tools.github_tools import download_repo_files_selective
from src.agent.tools.github_tools import get_github_repo_contents


class TestRepoManagementTools:
    """Test suite for repository management tools."""

    def test_clone_github_repo_to_temp_success(self):
        """Test successful repository cloning."""
        with (
            patch("subprocess.run") as mock_run,
            patch(
                "src.agent.tools.github_tools.get_github_repo_info"
            ) as mock_repo_info,
            patch("tempfile.mkdtemp") as mock_mktemp,
        ):
            # Setup mocks
            mock_mktemp.return_value = "/tmp/test_repo"
            mock_repo_info.return_value = {
                "clone_url": "https://github.com/test/repo.git"
            }
            mock_run.return_value = Mock(returncode=0, stderr="")

            # Test
            result = clone_github_repo_to_temp("test", "repo")

            # Verify
            assert result == "/tmp/test_repo"
            mock_run.assert_called_once()
            mock_repo_info.assert_called_once_with("test", "repo")

    def test_clone_github_repo_to_temp_failure(self):
        """Test repository cloning failure."""
        with (
            patch("subprocess.run") as mock_run,
            patch(
                "src.agent.tools.github_tools.get_github_repo_info"
            ) as mock_repo_info,
            patch("tempfile.mkdtemp") as mock_mktemp,
            patch("shutil.rmtree") as mock_rmtree,
        ):
            # Setup mocks
            mock_mktemp.return_value = "/tmp/test_repo"
            mock_repo_info.return_value = {
                "clone_url": "https://github.com/test/repo.git"
            }
            mock_run.side_effect = subprocess.CalledProcessError(
                1, "git", "Clone failed"
            )

            # Test
            with pytest.raises(GitHubAPIError):
                clone_github_repo_to_temp("test", "repo")

            # Verify cleanup was called
            mock_rmtree.assert_called_once_with("/tmp/test_repo", ignore_errors=True)

    def test_download_github_repo_archive_success(self):
        """Test successful archive download."""
        with (
            patch("requests.get") as mock_get,
            patch("tempfile.mkdtemp") as mock_mktemp,
            patch("zipfile.ZipFile") as mock_zipfile,
            patch("os.listdir") as mock_listdir,
            patch("os.remove") as mock_remove,
        ):
            # Setup mocks
            mock_mktemp.return_value = "/tmp/test_archive"
            mock_response = Mock()
            mock_response.content = b"fake zip content"
            mock_response.raise_for_status.return_value = None
            mock_get.return_value = mock_response
            mock_listdir.return_value = ["test-repo-main"]

            # Test
            result = download_github_repo_archive("test", "repo")

            # Verify
            assert result == "/tmp/test_archive/test-repo-main"
            mock_get.assert_called_once()
            mock_zipfile.assert_called_once()

    def test_cleanup_temp_directory_success(self):
        """Test successful temporary directory cleanup."""
        with (
            patch("shutil.rmtree") as mock_rmtree,
            patch("os.path.exists") as mock_exists,
            patch("os.path.isdir") as mock_isdir,
            patch("os.path.abspath") as mock_abspath,
            patch("tempfile.gettempdir") as mock_gettempdir,
            patch("os.path.basename") as mock_basename,
        ):
            # Setup mocks
            mock_abspath.return_value = "/tmp/repo_test_123"
            mock_gettempdir.return_value = "/tmp"
            mock_basename.return_value = "repo_test_123"
            mock_exists.return_value = True
            mock_isdir.return_value = True

            # Test
            result = cleanup_temp_directory("/tmp/repo_test_123")

            # Verify
            assert "Successfully cleaned up" in result
            mock_rmtree.assert_called_once_with(
                "/tmp/repo_test_123", ignore_errors=True
            )

    def test_cleanup_temp_directory_invalid_path(self):
        """Test cleanup with invalid path."""
        with pytest.raises(ValidationError):
            cleanup_temp_directory("")

    def test_get_github_repo_contents_success(self):
        """Test successful repository contents retrieval."""
        with patch("src.agent.tools.github_tools.github_client") as mock_client:
            # Setup mock
            mock_client._make_request.return_value = [
                {"name": "README.md", "type": "file", "path": "README.md"},
                {"name": "src", "type": "dir", "path": "src"},
            ]

            # Test
            result = get_github_repo_contents("test", "repo")

            # Verify
            assert len(result) == 2
            assert result[0]["name"] == "README.md"
            assert result[1]["name"] == "src"
            mock_client._make_request.assert_called_once()

    def test_download_repo_files_selective_success(self):
        """Test successful selective file download."""
        with (
            patch("tempfile.mkdtemp") as mock_mktemp,
            patch(
                "src.agent.tools.github_tools.get_github_repo_contents"
            ) as mock_contents,
            patch("src.agent.tools.github_tools.get_github_file") as mock_get_file,
            patch("os.makedirs") as mock_makedirs,
            patch("builtins.open", create=True) as mock_open,
        ):
            # Setup mocks
            mock_mktemp.return_value = "/tmp/selective_test"
            mock_contents.return_value = [
                {"name": "README.md", "type": "file", "path": "README.md"},
                {"name": "main.py", "type": "file", "path": "src/main.py"},
                {"name": "utils.py", "type": "file", "path": "src/utils.py"},
            ]
            mock_get_file.side_effect = [
                "# README content",
                "print('hello')",
                "def util(): pass",
            ]

            # Test
            temp_dir, files = download_repo_files_selective(
                "test", "repo", file_patterns=[".py", ".md"]
            )

            # Verify
            assert temp_dir == "/tmp/selective_test"
            assert len(files) == 3
            mock_get_file.assert_called()

    def test_validation_errors(self):
        """Test parameter validation."""
        # Test empty owner
        with pytest.raises(ValidationError):
            clone_github_repo_to_temp("", "repo")

        # Test invalid branch
        with pytest.raises(ValidationError):
            clone_github_repo_to_temp("test", "repo", branch="")

        # Test invalid depth
        with pytest.raises(ValidationError):
            clone_github_repo_to_temp("test", "repo", depth=-1)

        # Test invalid file patterns
        with pytest.raises(ValidationError):
            download_repo_files_selective("test", "repo", file_patterns="invalid")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
