"""File operation tools for the Code Agent using Strands Agents."""

import os
import pathlib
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


from ...config.settings import Settings
from ...utils.error_handler import FileOperationError
from ...utils.error_handler import SecurityError
from ...utils.error_handler import ValidationError
from ...utils.error_handler import validate_file_path
from ...utils.logger import log_file_operation
from ...utils.logger import log_security_event
from ...utils.playground import PlaygroundManager


@tool
def read_file(path: str) -> str:
    """
    Read contents of a file.

    Args:
        path: The file path to read from

    Returns:
        The contents of the file as a string

    Raises:
        FileOperationError: If file cannot be read
        ValidationError: If file path is invalid
        SecurityError: If file path poses security risk
    """
    try:
        # Validate file path
        validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)

        # Check if file exists
        if not os.path.exists(path):
            raise FileOperationError(f"File does not exist: {path}", path, "read")

        # Check if it's actually a file (not a directory)
        if not os.path.isfile(path):
            raise FileOperationError(f"Path is not a file: {path}", path, "read")

        # Check file size
        file_size = os.path.getsize(path)
        if file_size > Settings.MAX_FILE_SIZE:
            raise FileOperationError(
                f"File too large ({file_size} bytes). Maximum allowed: {Settings.MAX_FILE_SIZE} bytes",
                path,
                "read",
            )

        # Read file content
        with open(path, encoding="utf-8") as file:
            content = file.read()

        log_file_operation("READ", path, True, file_size)
        return content

    except (FileOperationError, ValidationError, SecurityError):
        log_file_operation("READ", path, False)
        raise
    except UnicodeDecodeError as e:
        log_file_operation("READ", path, False)
        raise FileOperationError(f"File encoding error: {str(e)}", path, "read")
    except PermissionError as e:
        log_file_operation("READ", path, False)
        log_security_event(
            "FILE_PERMISSION_DENIED", f"Read access denied for {path}", "WARNING"
        )
        raise FileOperationError(f"Permission denied: {str(e)}", path, "read")
    except Exception as e:
        log_file_operation("READ", path, False)
        raise FileOperationError(
            f"Unexpected error reading file: {str(e)}", path, "read"
        )


@tool
def write_file(path: str, content: str, append: bool = False) -> str:
    """
    Write content to a file.

    Args:
        path: The file path to write to
        content: The content to write
        append: Whether to append to the file (default: False, overwrites)

    Returns:
        Success message with file information

    Raises:
        FileOperationError: If file cannot be written
        ValidationError: If parameters are invalid
        SecurityError: If file path poses security risk
    """
    try:
        # Validate inputs
        validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)

        if not isinstance(content, str):
            raise ValidationError(
                "Content must be a string", field="content", value=type(content)
            )

        # Check content size
        content_size = len(content.encode("utf-8"))
        if content_size > Settings.MAX_FILE_SIZE:
            raise ValidationError(
                f"Content too large ({content_size} bytes). Maximum allowed: {Settings.MAX_FILE_SIZE} bytes",
                field="content_size",
                value=content_size,
            )

        # Ensure directory exists
        directory = os.path.dirname(path)
        if directory:
            pathlib.Path(directory).mkdir(parents=True, exist_ok=True)

        # Write file
        mode = "a" if append else "w"
        operation = "APPEND" if append else "WRITE"

        with open(path, mode, encoding="utf-8") as file:
            file.write(content)

        final_size = os.path.getsize(path)
        log_file_operation(operation, path, True, final_size)

        return f"Successfully {'appended to' if append else 'wrote'} file '{path}' ({final_size} bytes)"

    except (ValidationError, SecurityError):
        log_file_operation("WRITE", path, False)
        raise
    except PermissionError as e:
        log_file_operation("WRITE", path, False)
        log_security_event(
            "FILE_PERMISSION_DENIED", f"Write access denied for {path}", "WARNING"
        )
        raise FileOperationError(f"Permission denied: {str(e)}", path, "write")
    except OSError as e:
        log_file_operation("WRITE", path, False)
        raise FileOperationError(f"File system error: {str(e)}", path, "write")
    except Exception as e:
        log_file_operation("WRITE", path, False)
        raise FileOperationError(
            f"Unexpected error writing file: {str(e)}", path, "write"
        )


@tool
def list_files(
    directory_path: str = ".", pattern: str = "*", recursive: bool = False
) -> list[dict[str, Any]]:
    """
    List files in a directory with metadata.

    Args:
        directory_path: Directory to list files from (default: current directory)
        pattern: File pattern to match (default: all files)
        recursive: Whether to search recursively (default: False)

    Returns:
        List of dictionaries containing file information

    Raises:
        FileOperationError: If directory cannot be accessed
        ValidationError: If parameters are invalid
    """
    try:
        # Validate directory path
        if ".." in directory_path:
            raise SecurityError(
                "Path traversal detected in directory path",
                security_issue="path_traversal",
            )

        # Check if directory exists
        if not os.path.exists(directory_path):
            raise FileOperationError(
                f"Directory does not exist: {directory_path}", directory_path, "list"
            )

        if not os.path.isdir(directory_path):
            raise FileOperationError(
                f"Path is not a directory: {directory_path}", directory_path, "list"
            )

        files_info = []

        if recursive:
            # Use pathlib for recursive search
            path_obj = pathlib.Path(directory_path)
            file_paths = path_obj.rglob(pattern)
        else:
            # Use pathlib for non-recursive search
            path_obj = pathlib.Path(directory_path)
            file_paths = path_obj.glob(pattern)

        for file_path in file_paths:
            if file_path.is_file():
                try:
                    stat_info = file_path.stat()
                    file_info = {
                        "name": file_path.name,
                        "path": str(file_path),
                        "size": stat_info.st_size,
                        "modified": stat_info.st_mtime,
                        "extension": file_path.suffix.lower(),
                        "is_readable": os.access(file_path, os.R_OK),
                        "is_writable": os.access(file_path, os.W_OK),
                    }

                    # Check if file extension is allowed
                    if file_path.suffix.lower() in Settings.ALLOWED_FILE_EXTENSIONS:
                        file_info["is_allowed"] = True
                    else:
                        file_info["is_allowed"] = False

                    files_info.append(file_info)

                except OSError:
                    # Skip files we can't access
                    continue

        # Sort by name
        files_info.sort(key=lambda x: str(x["name"]))

        log_file_operation("LIST", directory_path, True, len(files_info))
        return files_info

    except (SecurityError, ValidationError):
        log_file_operation("LIST", directory_path, False)
        raise
    except PermissionError as e:
        log_file_operation("LIST", directory_path, False)
        log_security_event(
            "DIRECTORY_PERMISSION_DENIED",
            f"List access denied for {directory_path}",
            "WARNING",
        )
        raise FileOperationError(f"Permission denied: {str(e)}", directory_path, "list")
    except Exception as e:
        log_file_operation("LIST", directory_path, False)
        raise FileOperationError(
            f"Unexpected error listing files: {str(e)}", directory_path, "list"
        )


@tool
def delete_file(path: str) -> str:
    """
    Delete a file.

    Args:
        path: The file path to delete

    Returns:
        Success message

    Raises:
        FileOperationError: If file cannot be deleted
        ValidationError: If file path is invalid
        SecurityError: If file path poses security risk
    """
    try:
        # Validate file path
        validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)

        # Check if file exists
        if not os.path.exists(path):
            raise FileOperationError(f"File does not exist: {path}", path, "delete")

        if not os.path.isfile(path):
            raise FileOperationError(f"Path is not a file: {path}", path, "delete")

        # Log security event for file deletion
        log_security_event("FILE_DELETION", f"Deleting file: {path}", "INFO")

        # Delete file
        os.remove(path)

        log_file_operation("DELETE", path, True)
        return f"Successfully deleted file '{path}'"

    except (ValidationError, SecurityError):
        log_file_operation("DELETE", path, False)
        raise
    except PermissionError as e:
        log_file_operation("DELETE", path, False)
        log_security_event(
            "FILE_PERMISSION_DENIED", f"Delete access denied for {path}", "WARNING"
        )
        raise FileOperationError(f"Permission denied: {str(e)}", path, "delete")
    except Exception as e:
        log_file_operation("DELETE", path, False)
        raise FileOperationError(
            f"Unexpected error deleting file: {str(e)}", path, "delete"
        )


@tool
def file_exists(path: str) -> bool:
    """
    Check if a file exists.

    Args:
        path: The file path to check

    Returns:
        True if file exists, False otherwise

    Raises:
        ValidationError: If file path is invalid
        SecurityError: If file path poses security risk
    """
    try:
        validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)
        return os.path.isfile(path)
    except (ValidationError, SecurityError):
        raise


class FileTools:
    """
    File operations wrapper class for the Code Assistant Agent.
    """

    def __init__(self):
        """Initialize FileTools."""
        pass

    def read_file(self, path: str) -> str:
        """Read contents of a file."""
        # Direct call to avoid type issues
        try:
            # Validate file path
            validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)

            # Check if file exists
            if not os.path.exists(path):
                raise FileOperationError(f"File does not exist: {path}", path, "read")

            # Check if it's actually a file (not a directory)
            if not os.path.isfile(path):
                raise FileOperationError(f"Path is not a file: {path}", path, "read")

            # Check file size
            file_size = os.path.getsize(path)
            if file_size > Settings.MAX_FILE_SIZE:
                raise FileOperationError(
                    f"File too large ({file_size} bytes). Maximum allowed: {Settings.MAX_FILE_SIZE} bytes",
                    path,
                    "read",
                )

            # Read file content
            with open(path, encoding="utf-8") as file:
                content = file.read()

            log_file_operation("READ", path, True, file_size)
            return content

        except (FileOperationError, ValidationError, SecurityError):
            log_file_operation("READ", path, False)
            raise
        except UnicodeDecodeError as e:
            log_file_operation("READ", path, False)
            raise FileOperationError(f"File encoding error: {str(e)}", path, "read")
        except PermissionError as e:
            log_file_operation("READ", path, False)
            log_security_event(
                "FILE_PERMISSION_DENIED", f"Read access denied for {path}", "WARNING"
            )
            raise FileOperationError(f"Permission denied: {str(e)}", path, "read")
        except Exception as e:
            log_file_operation("READ", path, False)
            raise FileOperationError(
                f"Unexpected error reading file: {str(e)}", path, "read"
            )

    def write_file(self, path: str, content: str, append: bool = False) -> str:
        """Write content to a file."""
        # Direct implementation to avoid type issues with decorated functions
        try:
            # Validate inputs
            validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)

            if not isinstance(content, str):
                raise ValidationError(
                    "Content must be a string", field="content", value=type(content)
                )

            # Check content size
            content_size = len(content.encode("utf-8"))
            if content_size > Settings.MAX_FILE_SIZE:
                raise ValidationError(
                    f"Content too large ({content_size} bytes). Maximum allowed: {Settings.MAX_FILE_SIZE} bytes",
                    field="content_size",
                    value=content_size,
                )

            # Ensure directory exists
            directory = os.path.dirname(path)
            if directory:
                pathlib.Path(directory).mkdir(parents=True, exist_ok=True)

            # Write file
            mode = "a" if append else "w"
            operation = "APPEND" if append else "WRITE"

            with open(path, mode, encoding="utf-8") as file:
                file.write(content)

            final_size = os.path.getsize(path)
            log_file_operation(operation, path, True, final_size)

            return f"Successfully {'appended to' if append else 'wrote'} file '{path}' ({final_size} bytes)"

        except (ValidationError, SecurityError):
            log_file_operation("WRITE", path, False)
            raise
        except PermissionError as e:
            log_file_operation("WRITE", path, False)
            log_security_event(
                "FILE_PERMISSION_DENIED", f"Write access denied for {path}", "WARNING"
            )
            raise FileOperationError(f"Permission denied: {str(e)}", path, "write")
        except OSError as e:
            log_file_operation("WRITE", path, False)
            raise FileOperationError(f"File system error: {str(e)}", path, "write")
        except Exception as e:
            log_file_operation("WRITE", path, False)
            raise FileOperationError(
                f"Unexpected error writing file: {str(e)}", path, "write"
            )

    def list_files(
        self,
        directory_path: str = ".",
        pattern: str = "*",
        recursive: bool = False,
        max_files: int | None = None,
    ) -> list[dict[str, Any]]:
        """List files in a directory with metadata."""
        # Direct implementation to avoid type issues with decorated functions
        try:
            # Validate directory path
            if ".." in directory_path:
                raise SecurityError(
                    "Path traversal detected in directory path",
                    security_issue="path_traversal",
                )

            # Check if directory exists
            if not os.path.exists(directory_path):
                raise FileOperationError(
                    f"Directory does not exist: {directory_path}",
                    directory_path,
                    "list",
                )

            if not os.path.isdir(directory_path):
                raise FileOperationError(
                    f"Path is not a directory: {directory_path}", directory_path, "list"
                )

            files_info = []

            if recursive:
                # Use pathlib for recursive search
                path_obj = pathlib.Path(directory_path)
                file_paths = path_obj.rglob(pattern)
            else:
                # Use pathlib for non-recursive search
                path_obj = pathlib.Path(directory_path)
                file_paths = path_obj.glob(pattern)

            for file_path in file_paths:
                if file_path.is_file():
                    try:
                        stat_info = file_path.stat()
                        file_info = {
                            "name": file_path.name,
                            "path": str(file_path),
                            "size": stat_info.st_size,
                            "modified": stat_info.st_mtime,
                            "extension": file_path.suffix.lower(),
                            "is_readable": os.access(file_path, os.R_OK),
                            "is_writable": os.access(file_path, os.W_OK),
                        }

                        # Check if file extension is allowed
                        if file_path.suffix.lower() in Settings.ALLOWED_FILE_EXTENSIONS:
                            file_info["is_allowed"] = True
                        else:
                            file_info["is_allowed"] = False

                        files_info.append(file_info)

                    except OSError:
                        # Skip files we can't access
                        continue

            # Sort by name
            files_info.sort(key=lambda x: str(x["name"]))

            log_file_operation("LIST", directory_path, True, len(files_info))

            if max_files:
                return files_info[:max_files]
            return files_info

        except (SecurityError, ValidationError):
            log_file_operation("LIST", directory_path, False)
            raise
        except PermissionError as e:
            log_file_operation("LIST", directory_path, False)
            log_security_event(
                "DIRECTORY_PERMISSION_DENIED",
                f"List access denied for {directory_path}",
                "WARNING",
            )
            raise FileOperationError(
                f"Permission denied: {str(e)}", directory_path, "list"
            )
        except Exception as e:
            log_file_operation("LIST", directory_path, False)
            raise FileOperationError(
                f"Unexpected error listing files: {str(e)}", directory_path, "list"
            )

    def delete_file(self, path: str) -> str:
        """Delete a file."""
        # Direct implementation to avoid type issues with decorated functions
        try:
            # Validate file path
            validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)

            # Check if file exists
            if not os.path.exists(path):
                raise FileOperationError(f"File does not exist: {path}", path, "delete")

            if not os.path.isfile(path):
                raise FileOperationError(f"Path is not a file: {path}", path, "delete")

            # Log security event for file deletion
            log_security_event("FILE_DELETION", f"Deleting file: {path}", "INFO")

            # Delete file
            os.remove(path)

            log_file_operation("DELETE", path, True)
            return f"Successfully deleted file '{path}'"

        except (ValidationError, SecurityError):
            log_file_operation("DELETE", path, False)
            raise
        except PermissionError as e:
            log_file_operation("DELETE", path, False)
            log_security_event(
                "FILE_PERMISSION_DENIED", f"Delete access denied for {path}", "WARNING"
            )
            raise FileOperationError(f"Permission denied: {str(e)}", path, "delete")
        except Exception as e:
            log_file_operation("DELETE", path, False)
            raise FileOperationError(
                f"Unexpected error deleting file: {str(e)}", path, "delete"
            )

    def file_exists(self, path: str) -> bool:
        """Check if a file exists."""
        # Direct implementation to avoid type issues with decorated functions
        try:
            validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)
            return os.path.isfile(path)
        except (ValidationError, SecurityError):
            raise

    def get_file_info(self, path: str) -> dict[str, Any]:
        """Get detailed information about a file."""
        # Direct implementation to avoid type issues with decorated functions
        try:
            validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)

            if not os.path.exists(path):
                raise FileOperationError(f"File does not exist: {path}", path, "info")

            if not os.path.isfile(path):
                raise FileOperationError(f"Path is not a file: {path}", path, "info")

            stat_info = os.stat(path)
            file_path = pathlib.Path(path)

            info = {
                "name": file_path.name,
                "path": str(file_path.absolute()),
                "size": stat_info.st_size,
                "created": stat_info.st_ctime,
                "modified": stat_info.st_mtime,
                "accessed": stat_info.st_atime,
                "extension": file_path.suffix.lower(),
                "is_readable": os.access(path, os.R_OK),
                "is_writable": os.access(path, os.W_OK),
                "is_executable": os.access(path, os.X_OK),
                "is_allowed": file_path.suffix.lower()
                in Settings.ALLOWED_FILE_EXTENSIONS,
            }

            return info

        except (ValidationError, SecurityError):
            raise
        except Exception as e:
            raise FileOperationError(f"Error getting file info: {str(e)}", path, "info")


@tool
def get_file_info(path: str) -> dict[str, Any]:
    """
    Get detailed information about a file.

    Args:
        path: The file path to get information about

    Returns:
        Dictionary containing file metadata

    Raises:
        FileOperationError: If file cannot be accessed
        ValidationError: If file path is invalid
        SecurityError: If file path poses security risk
    """
    try:
        validate_file_path(path, Settings.ALLOWED_FILE_EXTENSIONS)

        if not os.path.exists(path):
            raise FileOperationError(f"File does not exist: {path}", path, "info")

        if not os.path.isfile(path):
            raise FileOperationError(f"Path is not a file: {path}", path, "info")

        stat_info = os.stat(path)
        file_path = pathlib.Path(path)

        info = {
            "name": file_path.name,
            "path": str(file_path.absolute()),
            "size": stat_info.st_size,
            "created": stat_info.st_ctime,
            "modified": stat_info.st_mtime,
            "accessed": stat_info.st_atime,
            "extension": file_path.suffix.lower(),
            "is_readable": os.access(path, os.R_OK),
            "is_writable": os.access(path, os.W_OK),
            "is_executable": os.access(path, os.X_OK),
            "is_allowed": file_path.suffix.lower() in Settings.ALLOWED_FILE_EXTENSIONS,
        }

        return info

    except (ValidationError, SecurityError):
        raise
    except Exception as e:
        raise FileOperationError(f"Error getting file info: {str(e)}", path, "info")


# Playground Tools


@tool
def playground_create_session(session_name: str | None = None) -> str:
    """
    Create a new playground session for temporary code testing.

    Args:
        session_name: Optional session name. If not provided, uses timestamp.

    Returns:
        Session ID and path information
    """
    try:
        playground = PlaygroundManager()
        session_id = playground.create_session(session_name)
        session_path = playground.get_session_path(session_id)

        return f"Created playground session '{session_id}' at: {session_path}"

    except Exception as e:
        raise FileOperationError(
            f"Failed to create playground session: {str(e)}", "", "playground"
        )


@tool
def playground_clone_repo(
    repo_url: str, session_name: str | None = None, target_dir: str | None = None
) -> str:
    """
    Clone a git repository into the playground.

    Args:
        repo_url: Git repository URL to clone
        session_name: Target session. If not provided, uses current session.
        target_dir: Target directory name. If not provided, infers from repo URL.

    Returns:
        Path to cloned repository
    """
    try:
        playground = PlaygroundManager()

        # Create session if none exists
        if session_name is None and playground.current_session is None:
            session_name = playground.create_session()

        clone_path = playground.clone_repository(repo_url, session_name, target_dir)

        return f"Successfully cloned {repo_url} to: {clone_path}"

    except Exception as e:
        raise FileOperationError(
            f"Failed to clone repository: {str(e)}", repo_url, "playground"
        )


@tool
def playground_run_command(
    command: str, session_name: str | None = None, working_dir: str | None = None
) -> dict:
    """
    Run a command in the playground.

    Args:
        command: Command to run (will be split on spaces)
        session_name: Target session. If not provided, uses current session.
        working_dir: Working directory relative to session root.

    Returns:
        Dictionary with command output (stdout, stderr, returncode)
    """
    try:
        playground = PlaygroundManager()

        # Split command string into list
        cmd_list = command.split()

        result = playground.run_command(cmd_list, session_name, working_dir)

        return {
            "command": command,
            "stdout": result["stdout"],
            "stderr": result["stderr"],
            "returncode": result["returncode"],
            "success": result["returncode"] == "0",
        }

    except Exception as e:
        raise FileOperationError(
            f"Failed to run command: {str(e)}", command, "playground"
        )


@tool
def playground_install_deps(
    session_name: str | None = None,
    working_dir: str | None = None,
    package_manager: str = "auto",
) -> dict:
    """
    Install dependencies in a playground project.

    Args:
        session_name: Target session. If not provided, uses current session.
        working_dir: Working directory relative to session root.
        package_manager: Package manager to use ("npm", "yarn", "pnpm", "auto")

    Returns:
        Installation result dictionary
    """
    try:
        playground = PlaygroundManager()

        result = playground.install_dependencies(
            session_name, working_dir, package_manager
        )

        return {
            "package_manager": package_manager,
            "stdout": result["stdout"],
            "stderr": result["stderr"],
            "returncode": result["returncode"],
            "success": result["returncode"] == "0",
        }

    except Exception as e:
        raise FileOperationError(
            f"Failed to install dependencies: {str(e)}", "", "playground"
        )


@tool
def playground_list_sessions() -> list:
    """
    List all playground sessions.

    Returns:
        List of session information dictionaries
    """
    try:
        playground = PlaygroundManager()
        return playground.list_sessions()

    except Exception as e:
        raise FileOperationError(f"Failed to list sessions: {str(e)}", "", "playground")


@tool
def playground_cleanup() -> list:
    """
    Clean up old playground sessions based on configured age limit.

    Returns:
        List of cleaned up session names
    """
    try:
        playground = PlaygroundManager()
        cleaned = playground.cleanup_old_sessions()

        return cleaned

    except Exception as e:
        raise FileOperationError(
            f"Failed to cleanup sessions: {str(e)}", "", "playground"
        )


@tool
def playground_remove_session(session_name: str) -> str:
    """
    Remove a specific playground session.

    Args:
        session_name: Name of session to remove

    Returns:
        Success message
    """
    try:
        playground = PlaygroundManager()
        success = playground.remove_session(session_name)

        if success:
            return f"Successfully removed session: {session_name}"
        else:
            return f"Failed to remove session: {session_name}"

    except Exception as e:
        raise FileOperationError(
            f"Failed to remove session: {str(e)}", session_name, "playground"
        )


@tool
def playground_info() -> dict:
    """
    Get playground information and current status.

    Returns:
        Dictionary with playground information
    """
    try:
        playground = PlaygroundManager()
        return playground.get_info()

    except Exception as e:
        raise FileOperationError(
            f"Failed to get playground info: {str(e)}", "", "playground"
        )
