"""Playground management for temporary code testing and operations."""

import contextlib
import os
import shutil
import subprocess
import time
from datetime import datetime
from datetime import timedelta
from pathlib import Path

from ..config.settings import Settings
from ..utils.logger import get_logger

logger = get_logger(__name__)


class PlaygroundManager:
    """Manages temporary playground directory for code testing and operations."""

    def __init__(self, base_dir: str | None = None):
        """Initialize playground manager.

        Args:
            base_dir: Base directory for playground. Defaults to Settings.PLAYGROUND_DIR
        """
        self.base_dir = Path(base_dir or Settings.PLAYGROUND_DIR)
        self.current_session: str | None = None
        self._ensure_playground_exists()

    def _ensure_playground_exists(self) -> None:
        """Ensure playground base directory exists."""
        self.base_dir.mkdir(parents=True, exist_ok=True)

        # Create .gitignore if it doesn't exist
        gitignore_path = self.base_dir / ".gitignore"
        if not gitignore_path.exists():
            gitignore_path.write_text("# Playground temporary files\n*\n!.gitignore\n")

    def create_session(self, session_name: str | None = None) -> str:
        """Create a new playground session.

        Args:
            session_name: Optional session name. If not provided, uses timestamp.

        Returns:
            Session ID
        """
        if session_name is None:
            session_name = f"session_{int(time.time())}"

        session_dir = self.base_dir / session_name
        session_dir.mkdir(parents=True, exist_ok=True)

        self.current_session = session_name
        logger.info(f"Created playground session: {session_name} at {session_dir}")

        return session_name

    def get_session_path(self, session_name: str | None = None) -> Path:
        """Get path to a playground session.

        Args:
            session_name: Session name. If not provided, uses current session.

        Returns:
            Path to session directory
        """
        session = session_name or self.current_session
        if not session:
            raise ValueError("No session specified and no current session")

        return self.base_dir / session

    def clone_repository(
        self,
        repo_url: str,
        session_name: str | None = None,
        target_dir: str | None = None,
    ) -> Path:
        """Clone a git repository into the playground.

        Args:
            repo_url: Git repository URL
            session_name: Session name. If not provided, uses current session.
            target_dir: Target directory name. If not provided, infers from repo URL.

        Returns:
            Path to cloned repository
        """
        session_path = self.get_session_path(session_name)

        if target_dir is None:
            # Extract repo name from URL
            target_dir = repo_url.split("/")[-1].replace(".git", "")

        clone_path = session_path / target_dir

        try:
            result = subprocess.run(
                ["git", "clone", repo_url, str(clone_path)],
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
            )

            if result.returncode != 0:
                raise RuntimeError(f"Git clone failed: {result.stderr}")

            logger.info(f"Cloned repository {repo_url} to {clone_path}")
            return clone_path

        except subprocess.TimeoutExpired:
            raise RuntimeError(f"Git clone timed out for repository: {repo_url}")
        except FileNotFoundError:
            raise RuntimeError("Git command not found. Please install git.")

    def run_command(
        self,
        command: list[str],
        session_name: str | None = None,
        working_dir: str | None = None,
        timeout: int = 300,
    ) -> dict[str, str]:
        """Run a command in the playground.

        Args:
            command: Command to run as list of strings
            session_name: Session name. If not provided, uses current session.
            working_dir: Working directory relative to session. Defaults to session root.
            timeout: Command timeout in seconds

        Returns:
            Dictionary with stdout, stderr, and returncode
        """
        session_path = self.get_session_path(session_name)

        cwd = session_path / working_dir if working_dir else session_path

        if not cwd.exists():
            raise ValueError(f"Working directory does not exist: {cwd}")

        try:
            result = subprocess.run(
                command, cwd=str(cwd), capture_output=True, text=True, timeout=timeout
            )

            logger.info(f"Executed command: {' '.join(command)} in {cwd}")

            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": str(result.returncode),
            }

        except subprocess.TimeoutExpired:
            raise RuntimeError(f"Command timed out: {' '.join(command)}")
        except FileNotFoundError:
            raise RuntimeError(f"Command not found: {command[0]}")

    def install_dependencies(
        self,
        session_name: str | None = None,
        working_dir: str | None = None,
        package_manager: str = "auto",
    ) -> dict[str, str]:
        """Install dependencies in a project.

        Args:
            session_name: Session name. If not provided, uses current session.
            working_dir: Working directory relative to session.
            package_manager: Package manager to use ("npm", "yarn", "pnpm", "auto")

        Returns:
            Command execution result
        """
        session_path = self.get_session_path(session_name)

        project_path = session_path / working_dir if working_dir else session_path

        # Auto-detect package manager if requested
        if package_manager == "auto":
            if (project_path / "yarn.lock").exists():
                package_manager = "yarn"
            elif (project_path / "pnpm-lock.yaml").exists():
                package_manager = "pnpm"
            elif (project_path / "package.json").exists():
                package_manager = "npm"
            elif (project_path / "requirements.txt").exists():
                package_manager = "pip"
            elif (project_path / "pyproject.toml").exists():
                package_manager = "uv"
            else:
                raise ValueError("Could not detect package manager")

        # Build command based on package manager
        commands = {
            "npm": ["npm", "install"],
            "yarn": ["yarn", "install"],
            "pnpm": ["pnpm", "install"],
            "pip": ["pip", "install", "-r", "requirements.txt"],
            "uv": ["uv", "sync"],
        }

        if package_manager not in commands:
            raise ValueError(f"Unsupported package manager: {package_manager}")

        command = commands[package_manager]
        return self.run_command(
            command, session_name, working_dir, timeout=600
        )  # 10 minute timeout

    def list_sessions(self) -> list[dict[str, str]]:
        """List all playground sessions.

        Returns:
            List of session information dictionaries
        """
        sessions: list[dict] = []

        if not self.base_dir.exists():
            return sessions

        for item in self.base_dir.iterdir():
            if item.is_dir() and item.name != ".git":
                stat = item.stat()
                sessions.append(
                    {
                        "name": item.name,
                        "path": str(item),
                        "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "size": self._get_directory_size(item),
                    }
                )

        return sorted(sessions, key=lambda x: x["modified"], reverse=True)

    def cleanup_old_sessions(self, max_age_hours: int | None = None) -> list[str]:
        """Clean up old playground sessions.

        Args:
            max_age_hours: Maximum age in hours. Defaults to Settings.PLAYGROUND_MAX_AGE_HOURS

        Returns:
            List of cleaned up session names
        """
        if not Settings.PLAYGROUND_AUTO_CLEANUP:
            logger.info("Playground auto-cleanup is disabled")
            return []

        max_age = max_age_hours or Settings.PLAYGROUND_MAX_AGE_HOURS
        cutoff_time = datetime.now() - timedelta(hours=max_age)

        cleaned_sessions = []

        for session_info in self.list_sessions():
            modified_time = datetime.fromisoformat(session_info["modified"])

            if modified_time < cutoff_time:
                session_path = Path(session_info["path"])
                try:
                    shutil.rmtree(session_path)
                    cleaned_sessions.append(session_info["name"])
                    logger.info(f"Cleaned up old session: {session_info['name']}")
                except Exception as e:
                    logger.error(
                        f"Failed to clean up session {session_info['name']}: {e}"
                    )

        return cleaned_sessions

    def remove_session(self, session_name: str) -> bool:
        """Remove a specific playground session.

        Args:
            session_name: Name of session to remove

        Returns:
            True if successful, False otherwise
        """
        session_path = self.base_dir / session_name

        if not session_path.exists():
            logger.warning(f"Session does not exist: {session_name}")
            return False

        try:
            shutil.rmtree(session_path)
            logger.info(f"Removed session: {session_name}")

            if self.current_session == session_name:
                self.current_session = None

            return True

        except Exception as e:
            logger.error(f"Failed to remove session {session_name}: {e}")
            return False

    def _get_directory_size(self, path: Path) -> str:
        """Get human-readable directory size.

        Args:
            path: Directory path

        Returns:
            Human-readable size string
        """
        total_size = 0

        try:
            for dirpath, _dirnames, filenames in os.walk(path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    with contextlib.suppress(OSError, FileNotFoundError):
                        total_size += os.path.getsize(filepath)
        except (OSError, PermissionError):
            return "Unknown"

        # Convert to human readable format
        for unit in ["B", "KB", "MB", "GB"]:
            if total_size < 1024.0:
                return f"{total_size:.1f} {unit}"
            total_size = int(total_size / 1024.0)

        return f"{total_size:.1f} TB"

    def get_info(self) -> dict[str, str]:
        """Get playground information.

        Returns:
            Dictionary with playground information
        """
        sessions = self.list_sessions()

        return {
            "base_dir": str(self.base_dir),
            "current_session": self.current_session or "None",
            "total_sessions": str(len(sessions)),
            "auto_cleanup": str(Settings.PLAYGROUND_AUTO_CLEANUP),
            "max_age_hours": str(Settings.PLAYGROUND_MAX_AGE_HOURS),
        }
