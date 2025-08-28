"""Unit tests for the Code Agent."""

import sys
from pathlib import Path
from unittest.mock import Mock
from unittest.mock import patch

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.agent.code_agent import CodeAgent
from src.agent.code_agent import create_agent
from src.agent.code_agent import quick_process
from src.config.settings import Settings
from src.utils.error_handler import ConfigurationError


class TestCodeAgent:
    """Test cases for CodeAgent class."""

    @pytest.fixture
    def mock_settings(self):
        """Mock settings for testing."""
        with patch.object(Settings, "validate", return_value=True):
            with patch.object(Settings, "AGENT_MODEL", "test-model"):
                with patch.object(Settings, "MAX_ITERATIONS", 5):
                    with patch.object(Settings, "AGENT_NAME", "TestAgent"):
                        yield

    @pytest.fixture
    def mock_agent(self):
        """Mock Strands Agent for testing."""
        with patch("src.agent.code_agent.Agent") as mock:
            mock_instance = Mock()
            mock.return_value = mock_instance
            yield mock_instance

    def test_agent_initialization(self, mock_settings, mock_agent):
        """Test agent initialization."""
        agent = CodeAgent()

        assert agent.agent_name == "TestAgent"
        assert agent.model == "test-model"
        assert agent.max_iterations == 5
        assert len(agent.all_tools) == 12  # 6 file tools + 6 github tools

    def test_agent_initialization_with_params(self, mock_settings, mock_agent):
        """Test agent initialization with custom parameters."""
        agent = CodeAgent(model="custom-model", max_iterations=10)

        assert agent.model == "custom-model"
        assert agent.max_iterations == 10

    def test_agent_initialization_failure(self):
        """Test agent initialization failure."""
        with patch.object(
            Settings, "validate", side_effect=ValueError("Invalid config")
        ):
            with pytest.raises(ConfigurationError):
                CodeAgent()

    def test_process_request_success(self, mock_settings, mock_agent):
        """Test successful request processing."""
        mock_agent.run.return_value = Mock(content="Test response")

        agent = CodeAgent()
        result = agent.process_request("test prompt")

        assert result["success"] is True
        assert result["response"] == "Test response"
        assert "metadata" in result
        assert result["metadata"]["agent_name"] == "TestAgent"

    def test_process_request_with_context(self, mock_settings, mock_agent):
        """Test request processing with context."""
        mock_agent.run.return_value = "Test response"

        agent = CodeAgent()
        context = {"key": "value"}
        result = agent.process_request("test prompt", context)

        assert result["success"] is True
        mock_agent.run.assert_called_once()
        call_args = mock_agent.run.call_args[0][0]
        assert "Context:" in call_args
        assert "User Request:" in call_args

    def test_process_request_error(self, mock_settings, mock_agent):
        """Test request processing error handling."""
        mock_agent.run.side_effect = Exception("Test error")

        agent = CodeAgent()
        result = agent.process_request("test prompt")

        assert result["success"] is False
        assert "error" in result

    def test_get_available_tools(self, mock_settings, mock_agent):
        """Test getting available tools."""
        agent = CodeAgent()
        tools = agent.get_available_tools()

        assert len(tools) == 12
        assert all("name" in tool for tool in tools)
        assert all("description" in tool for tool in tools)
        assert all("module" in tool for tool in tools)

    def test_get_agent_status(self, mock_settings, mock_agent):
        """Test getting agent status."""
        agent = CodeAgent()
        status = agent.get_agent_status()

        assert status["agent_name"] == "TestAgent"
        assert status["model"] == "test-model"
        assert status["max_iterations"] == 5
        assert status["tools_count"] == 12
        assert "configuration" in status

    def test_validate_environment_success(self, mock_settings, mock_agent):
        """Test successful environment validation."""
        with patch("src.agent.tools.github_tools.github_client") as mock_client:
            mock_client._make_request.return_value = {}

            agent = CodeAgent()
            result = agent.validate_environment()

            assert result["success"] is True
            assert result["overall_status"] == "valid"

    def test_validate_environment_failure(self, mock_settings, mock_agent):
        """Test environment validation with failures."""
        with patch.object(Settings, "validate", side_effect=ValueError("Config error")):
            agent = CodeAgent()
            result = agent.validate_environment()

            assert result["success"] is True
            assert result["overall_status"] == "invalid"
            assert len(result["details"]["configuration"]["issues"]) > 0

    def test_shutdown(self, mock_settings, mock_agent):
        """Test agent shutdown."""
        with patch("src.agent.tools.github_tools.github_client") as mock_client:
            mock_client.session = Mock()

            agent = CodeAgent()
            agent.shutdown()  # Should not raise exception

            mock_client.session.close.assert_called_once()


class TestConvenienceFunctions:
    """Test convenience functions."""

    @patch("src.agent.code_agent.CodeAgent")
    def test_create_agent(self, mock_code_agent):
        """Test create_agent function."""
        mock_instance = Mock()
        mock_code_agent.return_value = mock_instance

        result = create_agent(model="test-model", max_iterations=10)

        assert result == mock_instance
        mock_code_agent.assert_called_once_with(model="test-model", max_iterations=10)

    @patch("src.agent.code_agent.create_agent")
    def test_quick_process_success(self, mock_create_agent):
        """Test quick_process function success."""
        mock_agent = Mock()
        mock_agent.process_request.return_value = {
            "success": True,
            "response": "Test response",
        }
        mock_create_agent.return_value = mock_agent

        result = quick_process("test prompt")

        assert result == "Test response"
        mock_agent.process_request.assert_called_once_with("test prompt", None)

    @patch("src.agent.code_agent.create_agent")
    def test_quick_process_error(self, mock_create_agent):
        """Test quick_process function error."""
        mock_agent = Mock()
        mock_agent.process_request.return_value = {
            "success": False,
            "message": "Test error",
        }
        mock_create_agent.return_value = mock_agent

        result = quick_process("test prompt")

        assert result.startswith("Error:")
        assert "Test error" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
