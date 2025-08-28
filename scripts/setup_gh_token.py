#!/usr/bin/env python3
"""
Setup GitHub token from GitHub CLI and store in secure storage.

This script extracts the GitHub CLI token and stores it in the same secure
storage system used by our OAuth tokens for consistent management.
"""

import argparse
import subprocess
import sys
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.auth.models import OAuthToken
from src.auth.secure_storage import SecureTokenStorage
from src.utils.logger import get_logger

logger = get_logger(__name__)


def check_gh_cli_installed() -> bool:
    """Check if GitHub CLI is installed and accessible."""
    try:
        result = subprocess.run(
            ["gh", "--version"], capture_output=True, text=True, timeout=10
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def check_gh_auth_status() -> bool:
    """Check if user is authenticated with GitHub CLI."""
    try:
        result = subprocess.run(
            ["gh", "auth", "status"], capture_output=True, text=True, timeout=10
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def get_gh_token() -> str | None:
    """Extract GitHub token from GitHub CLI."""
    try:
        result = subprocess.run(
            ["gh", "auth", "token"], capture_output=True, text=True, timeout=10
        )

        if result.returncode == 0:
            token = result.stdout.strip()
            if token and token.startswith(("ghp_", "gho_", "ghu_", "ghs_", "ghr_")):
                return token
            else:
                logger.warning("GitHub CLI returned unexpected token format")
                return None
        else:
            logger.error(f"GitHub CLI auth token failed: {result.stderr}")
            return None

    except subprocess.TimeoutExpired:
        logger.error("GitHub CLI command timed out")
        return None
    except FileNotFoundError:
        logger.error("GitHub CLI not found in PATH")
        return None


def store_token_securely(token: str, user_id: str = "cli") -> bool:
    """Store GitHub CLI token in secure storage."""
    try:
        storage = SecureTokenStorage()

        # Create OAuth token-like object for consistency
        token_type = "Bearer"  # Standard OAuth token type
        oauth_token = OAuthToken(
            access_token=token,
            token_type=token_type,
            scope="repo read:user user:email",  # GitHub CLI default scopes
            # Note: GitHub CLI tokens don't expire, but we don't set expires_at
        )

        # Store with consistent naming pattern
        success = storage.store_token(f"github-{user_id}", oauth_token)

        if success:
            logger.info(f"GitHub CLI token stored securely as 'github-{user_id}'")
            return True
        else:
            logger.error("Failed to store token in secure storage")
            return False

    except Exception as e:
        logger.error(f"Error storing token: {e}")
        return False


def get_gh_user_info(token: str) -> dict | None:
    """Get GitHub user information to verify token."""
    try:
        import requests

        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "code-assistant/1.0",
        }

        response = requests.get(
            "https://api.github.com/user", headers=headers, timeout=10
        )

        if response.status_code == 200:
            user_data = response.json()
            return {
                "login": user_data.get("login"),
                "name": user_data.get("name"),
                "email": user_data.get("email"),
                "id": user_data.get("id"),
            }
        else:
            logger.warning(f"GitHub API returned status {response.status_code}")
            return None

    except Exception as e:
        logger.warning(f"Failed to get user info: {e}")
        return None


def main():
    """Main script execution."""
    parser = argparse.ArgumentParser(
        description="Extract GitHub CLI token and store in secure storage",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python setup_gh_token.py                    # Store token as 'github-cli'
  python setup_gh_token.py --user-id dev      # Store token as 'github-dev'
  python setup_gh_token.py --check-only       # Just check status
  python setup_gh_token.py --force            # Overwrite existing token
        """,
    )

    parser.add_argument(
        "--user-id", default="cli", help="User ID for token storage (default: cli)"
    )

    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Only check GitHub CLI status, don't store token",
    )

    parser.add_argument(
        "--force", action="store_true", help="Overwrite existing stored token"
    )

    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")

    args = parser.parse_args()

    if args.verbose:
        import logging

        logging.basicConfig(level=logging.DEBUG)

    print("🔍 GitHub CLI Token Setup\n")

    # Check if GitHub CLI is installed
    if not check_gh_cli_installed():
        print("❌ GitHub CLI is not installed or not in PATH")
        print(
            "   Install with: brew install gh  (macOS) or visit https://cli.github.com/"
        )
        return 1

    print("✅ GitHub CLI is installed")

    # Check authentication status
    if not check_gh_auth_status():
        print("❌ Not authenticated with GitHub CLI")
        print("   Run: gh auth login")
        return 1

    print("✅ Authenticated with GitHub CLI")

    if args.check_only:
        print("\n✅ GitHub CLI status check complete")
        return 0

    # Get token from GitHub CLI
    print("\n🔑 Extracting token from GitHub CLI...")
    token = get_gh_token()

    if not token:
        print("❌ Failed to extract token from GitHub CLI")
        return 1

    print("✅ Token extracted successfully")

    # Verify token by getting user info
    print("\n👤 Verifying token with GitHub API...")
    user_info = get_gh_user_info(token)

    if not user_info:
        print("❌ Token validation failed")
        return 1

    print(f"✅ Token valid for user: {user_info['login']} ({user_info['name']})")

    # Check if token already exists
    storage = SecureTokenStorage()
    token_key = f"github-{args.user_id}"
    existing_token = storage.retrieve_token(token_key)

    if existing_token and not args.force:
        print(f"\n⚠️  Token already exists for 'github-{args.user_id}'")
        print("   Use --force to overwrite or choose a different --user-id")
        return 1

    # Store token securely
    print(f"\n💾 Storing token securely as 'github-{args.user_id}'...")

    if store_token_securely(token, args.user_id):
        print("✅ Token stored successfully!")
        print("\n🎯 Your GitHub CLI token is now available to the Code Assistant")
        print(f"   Token stored as: github-{args.user_id}")
        print(f"   User: {user_info['login']} ({user_info['name']})")

        # Test token retrieval
        print("\n🔄 Testing token retrieval...")
        retrieved_token = storage.retrieve_token(token_key)
        if retrieved_token and retrieved_token.access_token == token:
            print("✅ Token retrieval test successful")
        else:
            print("❌ Token retrieval test failed")
            return 1

        return 0
    else:
        print("❌ Failed to store token")
        return 1


if __name__ == "__main__":
    sys.exit(main())
