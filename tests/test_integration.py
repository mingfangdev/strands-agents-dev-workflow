"""Integration tests for the Code Agent."""

import sys
import tempfile
from pathlib import Path
from unittest.mock import Mock
from unittest.mock import patch

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.agent.code_agent import CodeAgent
from src.config.settings import Settings


class TestIntegration:
    """Integration test cases."""

    @pytest.fixture
    def temp_directory(self):
        """Create temporary directory for testing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir

    @pytest.fixture
    def sample_files(self, temp_directory):
        """Create sample files for testing."""
        files = {}

        # Create sample Python file
        python_file = Path(temp_directory) / "sample.py"
        python_content = r'''def hello_world():
    """A simple hello world function."""
    return "Hello, World\!"

if __name__ == "__main__":
    print(hello_world())
'''
        python_file.write_text(python_content)
        files["python"] = {"path": str(python_file), "content": python_content}

        # Create sample text file
        text_file = Path(temp_directory) / "readme.txt"
        text_content = "This is a sample README file.\nIt contains some documentation."
        text_file.write_text(text_content)
        files["text"] = {"path": str(text_file), "content": text_content}

        # Create sample JSON file
        json_file = Path(temp_directory) / "config.json"
        json_content = '{\n  "name": "test-project",\n  "version": "1.0.0"\n}'
        json_file.write_text(json_content)
        files["json"] = {"path": str(json_file), "content": json_content}

        return files

    @pytest.fixture
    def mock_agent_setup(self):
        """Mock agent setup for integration testing."""
        with patch.object(Settings, "validate", return_value=True):
            with patch.object(Settings, "AGENT_MODEL", "test-model"):
                with patch.object(Settings, "MAX_ITERATIONS", 5):
                    with patch.object(Settings, "AGENT_NAME", "TestAgent"):
                        with patch.object(
                            Settings,
                            "ALLOWED_FILE_EXTENSIONS",
                            [".py", ".txt", ".json"],
                        ):
                            with patch.object(Settings, "MAX_FILE_SIZE", 10485760):
                                with patch(
                                    "src.agent.code_agent.Agent"
                                ) as mock_strands_agent:
                                    mock_instance = Mock()
                                    mock_strands_agent.return_value = mock_instance
                                    yield mock_instance

    def test_file_operations_workflow(
        self, mock_agent_setup, temp_directory, sample_files
    ):
        """Test complete file operations workflow."""
        mock_agent_setup.run.return_value = "File operations completed successfully"

        agent = CodeAgent()

        # Test 1: Read existing file
        result = agent.process_request(
            f"Read the contents of {sample_files['python']['path']}"
        )
        assert result["success"] is True

        # Test 2: List files in directory
        result = agent.process_request(f"List all files in {temp_directory}")
        assert result["success"] is True

        # Test 3: Create new file
        new_file_path = str(Path(temp_directory) / "new_file.txt")
        result = agent.process_request(
            f"Create a new file at {new_file_path} with content 'Hello from integration test'"
        )
        assert result["success"] is True

        # Verify the agent received the prompts
        assert mock_agent_setup.run.call_count == 3

    @patch("src.agent.tools.github_tools.github_client")
    def test_github_operations_workflow(self, mock_github_client, mock_agent_setup):
        """Test GitHub operations workflow."""
        # Mock GitHub API responses
        mock_github_client._make_request.side_effect = [
            # List repos response
            [
                {
                    "name": "test-repo",
                    "full_name": "owner/test-repo",
                    "description": "Test",
                }
            ],
            # Get file response
            {
                "type": "file",
                "content": "SGVsbG8sIFdvcmxkIQ==",
            },  # base64 encoded "Hello, World\!"
            # Create issue response
            {"number": 123, "html_url": "https://github.com/owner/repo/issues/123"},
        ]

        mock_agent_setup.run.return_value = "GitHub operations completed successfully"

        agent = CodeAgent()

        # Test 1: List repositories
        result = agent.process_request("List repositories for user 'testowner'")
        assert result["success"] is True

        # Test 2: Get file from repository
        result = agent.process_request("Get the README.md file from testowner/testrepo")
        assert result["success"] is True

        # Test 3: Create issue (in read-only mode)
        with patch.object(Settings, "GITHUB_READ_ONLY", True):
            result = agent.process_request(
                "Create an issue titled 'Test Issue' in testowner/testrepo"
            )
            assert result["success"] is True

        # Verify the agent received the prompts
        assert mock_agent_setup.run.call_count == 3

    def test_mixed_operations_workflow(
        self, mock_agent_setup, temp_directory, sample_files
    ):
        """Test workflow combining file and GitHub operations."""
        mock_agent_setup.run.return_value = "Mixed operations completed successfully"

        with patch("src.agent.tools.github_tools.github_client") as mock_github_client:
            mock_github_client._make_request.return_value = {
                "type": "file",
                "content": "SGVsbG8gZnJvbSBHaXRIdWIh",  # base64 encoded "Hello from GitHub\!"
            }

            agent = CodeAgent()

            # Complex workflow prompt
            complex_prompt = f"""
            1. Read the file {sample_files["python"]["path"]}
            2. Get the README.md from owner/repo on GitHub
            3. Create a summary file in {temp_directory}/summary.txt
            """

            result = agent.process_request(complex_prompt)
            assert result["success"] is True

            # Verify the agent received the prompt
            mock_agent_setup.run.assert_called_once()

    def test_error_handling_workflow(self, mock_agent_setup):
        """Test error handling in workflows."""
        # Simulate agent error
        mock_agent_setup.run.side_effect = Exception("Simulated agent error")

        agent = CodeAgent()

        result = agent.process_request("This will cause an error")

        assert result["success"] is False
        assert "error" in result
        assert "Simulated agent error" in str(result)

    def test_agent_validation_workflow(self, mock_agent_setup):
        """Test agent validation workflow."""
        with patch("src.agent.tools.github_tools.github_client") as mock_github_client:
            mock_github_client._make_request.return_value = {}

            agent = CodeAgent()

            # Test environment validation
            result = agent.validate_environment()

            assert result["success"] is True
            assert "overall_status" in result

    def test_agent_status_workflow(self, mock_agent_setup):
        """Test agent status retrieval workflow."""
        agent = CodeAgent()

        # Get agent status
        status = agent.get_agent_status()

        assert status["agent_name"] == "TestAgent"
        assert status["model"] == "test-model"
        assert status["max_iterations"] == 5
        assert status["tools_count"] == 12

    def test_available_tools_workflow(self, mock_agent_setup):
        """Test available tools retrieval workflow."""
        agent = CodeAgent()

        # Get available tools
        tools = agent.get_available_tools()

        assert len(tools) == 12
        assert all("name" in tool for tool in tools)
        assert all("description" in tool for tool in tools)

        # Verify we have both file and GitHub tools
        tool_names = [tool["name"] for tool in tools]
        assert "read_file" in tool_names
        assert "write_file" in tool_names
        assert "create_github_issue" in tool_names
        assert "get_github_file" in tool_names

    def test_shutdown_workflow(self, mock_agent_setup):
        """Test agent shutdown workflow."""
        with patch("src.agent.tools.github_tools.github_client") as mock_github_client:
            mock_github_client.session = Mock()

            agent = CodeAgent()

            # Test shutdown
            agent.shutdown()

            # Verify session was closed
            mock_github_client.session.close.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
