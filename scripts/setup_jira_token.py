#!/usr/bin/env python3
"""
Setup Jira OAuth token using interactive browser flow and store in secure storage.

This script mirrors setup_gh_token but for Jira using the existing JiraOAuthFlow.

Usage examples:
  python setup_jira_token.py --client-id $ATLASSIAN_CLIENT_ID --client-secret $ATLASSIAN_CLIENT_SECRET
  python setup_jira_token.py --client-id $ATLASSIAN_CLIENT_ID  # public app (no secret)
  python setup_jira_token.py --client-id $ATLASSIAN_CLIENT_ID --user-id myuser
"""

import argparse
import os
import sys
from pathlib import Path

# Project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.auth.flows.jira_flow import JiraOAuthFlow  # noqa: E402
from src.auth.secure_storage import SecureTokenStorage  # noqa: E402
from src.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Authenticate with Jira (Atlassian) and store OAuth token securely",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python setup_jira_token.py --client-id $ATLASSIAN_CLIENT_ID
  python setup_jira_token.py --client-id $ATLASSIAN_CLIENT_ID --client-secret $ATLASSIAN_CLIENT_SECRET --user-id cli
  python setup_jira_token.py --client-id $ATLASSIAN_CLIENT_ID --scopes read:jira-user read:jira-work offline_access
        """,
    )
    parser.add_argument(
        "--client-id",
        default=os.getenv("ATLASSIAN_CLIENT_ID"),
        help="Jira OAuth client ID (env ATLASSIAN_CLIENT_ID)",
    )
    parser.add_argument(
        "--client-secret",
        default=os.getenv("ATLASSIAN_CLIENT_SECRET"),
        help="Jira OAuth client secret (env ATLASSIAN_CLIENT_SECRET)",
    )
    parser.add_argument(
        "--user-id", default="cli", help="User ID label for stored token (default: cli)"
    )
    parser.add_argument(
        "--scopes", nargs="*", default=None, help="Override default scopes list"
    )
    parser.add_argument(
        "--port", type=int, default=8080, help="Callback port (default: 8080)"
    )
    args = parser.parse_args()

    if not args.client_id:
        print("❌ Missing --client-id (or set ATLASSIAN_CLIENT_ID)")
        return 1

    flow = JiraOAuthFlow(
        client_id=args.client_id,
        client_secret=args.client_secret or None,
        scopes=args.scopes,
        callback_port=args.port,
    )

    print("🔐 Starting Jira OAuth flow...")
    token = flow.authenticate(user_id=args.user_id)
    if not token:
        print("❌ Jira authentication failed")
        return 1

    storage = SecureTokenStorage()
    stored = storage.retrieve_token(f"jira-{args.user_id}")
    if stored and stored.access_token == token.access_token:
        print(f"✅ Token stored and verified: jira-{args.user_id}")
        return 0
    print("⚠️ Token retrieval verification failed (still usable if stored)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
