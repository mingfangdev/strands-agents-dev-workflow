import argparse
import os
import base64
import secrets
import hashlib

from src.auth.flows.jira_flow import JiraOAuthFlow


def mask_token(t: str) -> str:
    if not t:
        return ""
    if len(t) <= 10:
        return "*" * len(t)
    return f"{t[:6]}...{t[-4:]}"


def gen_pkce():
    v = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("utf-8").rstrip("=")
    c = (
        base64.urlsafe_b64encode(hashlib.sha256(v.encode("utf-8")).digest())
        .decode("utf-8")
        .rstrip("=")
    )
    return v, c


def main():
    parser = argparse.ArgumentParser(prog="run_jira_oauth")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument(
        "--scopes", type=str, default="read:jira-user read:jira-work offline_access"
    )
    parser.add_argument("--user-id", type=str, default="jira-cli")
    args = parser.parse_args()

    client_id = os.getenv("ATLASSIAN_CLIENT_ID")
    client_secret = os.getenv("ATLASSIAN_CLIENT_SECRET")

    if not client_id:
        print("ATLASSIAN_CLIENT_ID is required")
        raise SystemExit(2)

    scopes = args.scopes.split()

    flow = JiraOAuthFlow(
        client_id=client_id,
        client_secret=client_secret,
        scopes=scopes,
        callback_port=args.port,
    )
    token = flow.authenticate(user_id=args.user_id)

    if not token:
        print("Authentication failed")
        raise SystemExit(1)

    print(f"ACCESS_TOKEN_MASKED={mask_token(token.access_token)}")
    if token.expires_at:
        print(f"EXPIRES_AT={token.expires_at.isoformat()}")
    if token.scope:
        print(f"SCOPE={token.scope}")


if __name__ == "__main__":
    main()
