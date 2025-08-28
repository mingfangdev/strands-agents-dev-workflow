"""Unit tests for file tools."""

import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.agent.tools.file_tools import delete_file
from src.agent.tools.file_tools import file_exists
from src.agent.tools.file_tools import get_file_info
from src.agent.tools.file_tools import list_files
from src.agent.tools.file_tools import read_file
from src.agent.tools.file_tools import write_file
from src.utils.error_handler import FileOperationError
from src.utils.error_handler import SecurityError
from src.utils.error_handler import ValidationError


class TestFileTools:
    """Test cases for file operation tools."""

    def test_read_file_success(self):
        """Test successful file reading."""
        test_content = r"Hello, World\!"

        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(test_content)
            temp_path = f.name

        try:
            result = read_file(temp_path)
            assert result == test_content
        finally:
            os.unlink(temp_path)

    def test_read_file_not_found(self):
        """Test reading non-existent file."""
        with pytest.raises(FileOperationError) as exc_info:
            read_file("non_existent_file.txt")

        assert "does not exist" in str(exc_info.value)

    def test_read_file_path_traversal(self):
        """Test path traversal protection."""
        with pytest.raises(SecurityError) as exc_info:
            read_file("../../../etc/passwd")

        assert "path traversal" in str(exc_info.value).lower()

    def test_read_file_invalid_extension(self):
        """Test reading file with invalid extension."""
        with patch("src.config.settings.Settings.ALLOWED_FILE_EXTENSIONS", [".txt"]):
            with pytest.raises(ValidationError) as exc_info:
                read_file("test.exe")

            assert "not allowed" in str(exc_info.value)

    def test_read_file_too_large(self):
        """Test reading file that exceeds size limit."""
        with patch("src.config.settings.Settings.MAX_FILE_SIZE", 10):
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".txt", delete=False
            ) as f:
                f.write("This content is longer than 10 bytes")
                temp_path = f.name

            try:
                with pytest.raises(FileOperationError) as exc_info:
                    read_file(temp_path)

                assert "too large" in str(exc_info.value)
            finally:
                os.unlink(temp_path)

    def test_write_file_success(self):
        """Test successful file writing."""
        test_content = r"Hello, World\!"

        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            temp_path = f.name

        try:
            os.unlink(temp_path)  # Remove the file so we can test creation
            result = write_file(temp_path, test_content)

            assert "Successfully wrote" in result

            # Verify content was written
            with open(temp_path) as f:
                assert f.read() == test_content
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    def test_write_file_append(self):
        """Test file writing in append mode."""
        initial_content = "Hello"
        additional_content = r", World\!"

        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(initial_content)
            temp_path = f.name

        try:
            result = write_file(temp_path, additional_content, append=True)

            assert "appended" in result

            # Verify content was appended
            with open(temp_path) as f:
                assert f.read() == initial_content + additional_content
        finally:
            os.unlink(temp_path)

    def test_write_file_invalid_content(self):
        """Test writing non-string content."""
        with pytest.raises(ValidationError) as exc_info:
            write_file("test.txt", 123)

        assert "must be a string" in str(exc_info.value)

    def test_write_file_content_too_large(self):
        """Test writing content that exceeds size limit."""
        with patch("src.config.settings.Settings.MAX_FILE_SIZE", 10):
            large_content = "This content is definitely longer than 10 bytes"

            with pytest.raises(ValidationError) as exc_info:
                write_file("test.txt", large_content)

            assert "too large" in str(exc_info.value)

    def test_list_files_success(self):
        """Test successful file listing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            test_files = ["test1.txt", "test2.py", "test3.md"]
            for filename in test_files:
                (Path(temp_dir) / filename).touch()

            result = list_files(temp_dir)

            assert len(result) == 3
            file_names = [f["name"] for f in result]
            for filename in test_files:
                assert filename in file_names

    def test_list_files_with_pattern(self):
        """Test file listing with pattern filter."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            (Path(temp_dir) / "test1.txt").touch()
            (Path(temp_dir) / "test2.py").touch()
            (Path(temp_dir) / "test3.txt").touch()

            result = list_files(temp_dir, pattern="*.txt")

            assert len(result) == 2
            file_names = [f["name"] for f in result]
            assert "test1.txt" in file_names
            assert "test3.txt" in file_names
            assert "test2.py" not in file_names

    def test_list_files_recursive(self):
        """Test recursive file listing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create nested structure
            subdir = Path(temp_dir) / "subdir"
            subdir.mkdir()
            (Path(temp_dir) / "root.txt").touch()
            (subdir / "nested.txt").touch()

            result = list_files(temp_dir, recursive=True)

            assert len(result) == 2
            file_paths = [f["path"] for f in result]
            assert any("root.txt" in path for path in file_paths)
            assert any("nested.txt" in path for path in file_paths)

    def test_list_files_directory_not_found(self):
        """Test listing files in non-existent directory."""
        with pytest.raises(FileOperationError) as exc_info:
            list_files("non_existent_directory")

        assert "does not exist" in str(exc_info.value)

    def test_delete_file_success(self):
        """Test successful file deletion."""
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            temp_path = f.name

        # File should exist
        assert os.path.exists(temp_path)

        result = delete_file(temp_path)

        assert "Successfully deleted" in result
        assert not os.path.exists(temp_path)

    def test_delete_file_not_found(self):
        """Test deleting non-existent file."""
        with pytest.raises(FileOperationError) as exc_info:
            delete_file("non_existent_file.txt")

        assert "does not exist" in str(exc_info.value)

    def test_file_exists_true(self):
        """Test file_exists returns True for existing file."""
        with tempfile.NamedTemporaryFile(suffix=".txt") as f:
            assert file_exists(f.name) is True

    def test_file_exists_false(self):
        """Test file_exists returns False for non-existent file."""
        assert file_exists("non_existent_file.txt") is False

    def test_get_file_info_success(self):
        """Test getting file information."""
        test_content = r"Hello, World\!"

        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(test_content)
            temp_path = f.name

        try:
            info = get_file_info(temp_path)

            assert info["name"] == os.path.basename(temp_path)
            assert info["size"] == len(test_content)
            assert info["extension"] == ".txt"
            assert info["is_readable"] is True
            assert info["is_writable"] is True
        finally:
            os.unlink(temp_path)

    def test_get_file_info_not_found(self):
        """Test getting info for non-existent file."""
        with pytest.raises(FileOperationError) as exc_info:
            get_file_info("non_existent_file.txt")

        assert "does not exist" in str(exc_info.value)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
