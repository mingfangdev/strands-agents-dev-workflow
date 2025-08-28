import argparse
import os

from src.auth.flows.github_flow import GitHubOAuthFlow


def mask_token(t: str) -> str:
    if not t:
        return ""
    if len(t) <= 10:
        return "*" * len(t)
    return f"{t[:6]}...{t[-4:]}"


def main():
    parser = argparse.ArgumentParser(prog="run_oauth")
    parser.add_argument("--mode", choices=["redirect", "device"], default="redirect")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--scopes", type=str, default="repo read:user user:email")
    parser.add_argument("--user-id", type=str, default="cli")
    args = parser.parse_args()

    client_id = os.getenv("GITHUB_CLIENT_ID")
    client_secret = os.getenv("GITHUB_CLIENT_SECRET")

    if not client_id:
        print("GITHUB_CLIENT_ID is required")
        raise SystemExit(2)

    scopes = args.scopes.split()

    flow = GitHubOAuthFlow(
        client_id=client_id,
        client_secret=client_secret,
        scopes=scopes,
        callback_port=args.port,
    )

    if args.mode == "redirect":
        token = flow.authenticate(user_id=args.user_id)
    else:
        token = flow.device_flow_authenticate(user_id=args.user_id)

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
