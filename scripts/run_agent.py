#!/usr/bin/env python3
"""Main entry point for the Code Assistant application."""

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

# Ensure project root is on sys.path so `import src...` works
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


# ANSI color codes
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    # Basic colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    # Bright colors
    BRIGHT_BLACK = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # Background colors
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"


from src.agent.code_agent import CodeAssistantAgent
from src.agent.code_agent import create_code_assistant
from src.utils.env_validator import validate_and_report
from src.utils.error_handler import handle_error
from src.utils.logger import logger
from src.utils.logger import setup_logging
from src.utils.text_constants import AppConstants
from src.utils.text_constants import ArgumentHelp
from src.utils.text_constants import Formatters
from src.utils.text_constants import Icons
from src.utils.text_constants import LogMessages
from src.utils.text_constants import Messages
from src.utils.text_constants import Templates


def setup_argument_parser() -> argparse.ArgumentParser:
    """Set up command line argument parser."""
    parser = argparse.ArgumentParser(
        description=AppConstants.APP_DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=Templates.CLI_HELP,
    )

    # Operation modes
    parser.add_argument(
        "--interactive", "-i", action="store_true", help=ArgumentHelp.INTERACTIVE
    )

    parser.add_argument("--prompt", "-p", type=str, help=ArgumentHelp.PROMPT)

    parser.add_argument(
        "--health-check", action="store_true", help=ArgumentHelp.HEALTH_CHECK
    )

    parser.add_argument("--validate", action="store_true", help=ArgumentHelp.VALIDATE)

    parser.add_argument(
        "--skip-env-check",
        action="store_true",
        help="Skip environment validation checks at startup",
    )

    # Agent configuration
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help=ArgumentHelp.MODEL,
    )

    # Output options
    parser.add_argument("--json", action="store_true", help=ArgumentHelp.JSON)

    parser.add_argument(
        "--verbose", "-v", action="store_true", help=ArgumentHelp.VERBOSE
    )

    parser.add_argument("--debug", action="store_true", help=ArgumentHelp.DEBUG)

    parser.add_argument("--log-file", type=str, help=ArgumentHelp.LOG_FILE)

    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="Suppress all output except the agent response (for user-friendly examples)",
    )

    return parser


def print_result(result: Any, json_output: bool = False, quiet: bool = False):
    """Print result in appropriate format."""
    if quiet:
        # For quiet mode, only show the actual response content
        if isinstance(result, dict):
            if result.get("success"):
                print(result.get("response", Messages.OPERATION_SUCCESS))
            else:
                # Even in quiet mode, show errors but cleanly
                error_msg = result.get("message", Messages.UNKNOWN_ERROR)
                print(f"Error: {error_msg}")
        else:
            print(str(result))
        return  # Exit early to avoid duplicate output

    if json_output:
        print(json.dumps(result, indent=2, default=str))
    else:
        if isinstance(result, dict):
            if result.get("success"):
                print(result.get("response", Messages.OPERATION_SUCCESS))
                if "metadata" in result:
                    print(Formatters.metadata_display(result["metadata"]))
            else:
                error_msg = result.get("message", Messages.UNKNOWN_ERROR)
                error_code = result.get("error_code")
                print(Formatters.error_with_code(error_msg, error_code))
        else:
            print(str(result))


async def run_health_check(agent: CodeAssistantAgent, json_output: bool = False):
    """Run comprehensive health check."""
    print(Messages.HEALTH_CHECK_START)

    health = await agent.health_check()

    if json_output:
        print(json.dumps(health, indent=2))
        return

    # Core system checks
    core_components = ["strands", "settings"]
    for component in core_components:
        if component in health:
            print(Formatters.component_status(component, health[component]))

    # Optional features section
    print(f"\n{Colors.CYAN}📦 Optional Features:{Colors.RESET}")

    # GitHub integration
    github_auth = health.get("github_auth", False)
    github_mcp = health.get("github_mcp", False)
    github_tools_count = health.get("github_tools_count", 0)

    if github_auth:
        print(f"  {Icons.SUCCESS} GitHub authentication: Available")
        if github_mcp:
            print(
                f"  {Icons.SUCCESS} GitHub MCP connection: Working ({github_tools_count} tools)"
            )
        else:
            print(f"  {Icons.WARNING} GitHub MCP connection: Failed")
    else:
        print(
            f"  {Icons.INFO} GitHub authentication: Not configured (set GITHUB_PAT or run 'gh auth login')"
        )

    # Jira integration
    jira_auth = health.get("jira_auth", False)
    if jira_auth:
        print(f"  {Icons.SUCCESS} Jira authentication: Available")
    else:
        print(
            f"  {Icons.INFO} Jira authentication: Not configured (set ATLASSIAN_CLIENT_ID/SECRET)"
        )

    print(f"\n{Formatters.health_summary(health['overall'])}")


async def validate_configuration(agent: CodeAssistantAgent):
    """Validate agent configuration."""
    print(Messages.CONFIG_VALIDATION_START)

    # Import Settings and TokenResolver directly since CodeAssistantAgent doesn't expose them
    from src.auth.token_resolver import TokenResolver
    from src.config.settings import Settings

    settings = Settings()
    token_resolver = TokenResolver()

    # Check basic configuration
    model_name = agent.model if agent.model is not None else "default"
    print(
        Formatters.config_status(
            agent_model=model_name,
            github_url=settings.GITHUB_MCP_URL,
            read_only=settings.GITHUB_READ_ONLY,
        )
    )

    # Test token resolution
    try:
        token_info = await token_resolver.get_token_info()

        if token_info["status"] == "valid":
            print(Formatters.token_status(True, token_info["type"]))
        else:
            print(Messages.TOKEN_INVALID)

    except Exception as e:
        print(Messages.TOKEN_VALIDATION_FAILED.format(error=str(e)))

    print(Messages.CONFIG_VALIDATION_COMPLETE)


async def interactive_mode(agent: CodeAssistantAgent):
    """Run the agent in interactive mode."""
    import readline  # Enable readline for better input handling

    print(f"\n🤖 {Colors.BOLD}Code Assistant{Colors.RESET}")
    print(
        f"{Colors.DIM}Type 'help' for available commands, 'quit' to exit{Colors.RESET}"
    )
    print(f"{Colors.BRIGHT_BLACK}{'─' * 50}{Colors.RESET}")

    # Configure readline for better input experience
    try:
        readline.parse_and_bind("tab: complete")
        readline.parse_and_bind("set editing-mode emacs")
        readline.parse_and_bind("set show-all-if-ambiguous on")
        readline.parse_and_bind("set completion-ignore-case on")
    except Exception:
        pass  # Fallback if readline not available

    while True:
        try:
            # Flush stdout before input to ensure clean prompt
            sys.stdout.flush()
            user_input = input(f"\n{Colors.BRIGHT_BLUE}>{Colors.RESET} ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["quit", "exit", "q"]:
                print(f"\n{Colors.GREEN}Goodbye! 👋{Colors.RESET}")
                break

            if user_input.lower() in ["help", "h"]:
                await print_help()
                continue

            if user_input.lower() == "health":
                await run_health_check(agent)
                continue

            if user_input.lower() == "tools":
                print(f"\n{Colors.CYAN}📋 Available tools:{Colors.RESET}")
                print(
                    f"   {Colors.DIM}• File operations: read, write, list, delete{Colors.RESET}"
                )
                print(
                    f"   {Colors.DIM}• GitHub integration: repos, issues, pull requests{Colors.RESET}"
                )
                continue

            if user_input.lower() == "validate":
                await validate_configuration(agent)
                continue

            # Process regular prompt using chat method
            try:
                response = await agent.chat(user_input)
                # Format the response as success
                response_dict = {"success": True, "response": str(response)}
            except Exception as e:
                response_dict = {"success": False, "error": str(e)}

            # Extract and display the response cleanly with colors
            if response_dict.get("success"):
                print(f"\n{Colors.BG_BLUE}{Colors.WHITE} Assistant {Colors.RESET}")
                print(
                    f"{Colors.BRIGHT_WHITE}{response_dict.get('response', 'No response')}{Colors.RESET}"
                )
                print(f"{Colors.BRIGHT_BLACK}{'─' * 50}{Colors.RESET}")
            else:
                print(f"\n{Colors.BG_RED}{Colors.WHITE} Error {Colors.RESET}")
                print(
                    f"{Colors.BRIGHT_RED}❌ {response_dict.get('error', 'Unknown error')}{Colors.RESET}"
                )
                print(f"{Colors.BRIGHT_BLACK}{'─' * 50}{Colors.RESET}")

            # Flush output to ensure clean display
            sys.stdout.flush()

        except KeyboardInterrupt:
            print(
                f"\n\n{Colors.YELLOW}Operation interrupted. Goodbye! 👋{Colors.RESET}"
            )
            break
        except EOFError:
            print(f"\n\n{Colors.GREEN}Goodbye! 👋{Colors.RESET}")
            break
        except Exception as e:
            logger.error(LogMessages.INTERACTIVE_MODE_ERROR.format(error=str(e)))
            print(f"\n{Colors.RED}❌ Error: {str(e)}{Colors.RESET}")
            sys.stdout.flush()


async def print_help():
    """Print help information for interactive mode."""
    print(f"\n{Colors.CYAN}📖 Available Commands{Colors.RESET}")
    print(f"{Colors.BRIGHT_BLACK}{'─' * 30}{Colors.RESET}")
    print(f"  {Colors.BRIGHT_GREEN}help, h{Colors.RESET}        Show this help")
    print(f"  {Colors.BRIGHT_GREEN}tools{Colors.RESET}          List available tools")
    print(f"  {Colors.BRIGHT_GREEN}health{Colors.RESET}         Run health check")
    print(f"  {Colors.BRIGHT_GREEN}validate{Colors.RESET}       Validate configuration")
    print(f"  {Colors.BRIGHT_GREEN}quit, exit, q{Colors.RESET}  Exit the assistant")
    print(f"\n{Colors.CYAN}💡 Usage{Colors.RESET}")
    print(f"{Colors.BRIGHT_BLACK}{'─' * 30}{Colors.RESET}")
    print(f"  {Colors.DIM}Just type your request in natural language{Colors.RESET}")
    print(f"  {Colors.YELLOW}Examples:{Colors.RESET}")
    print(f"    {Colors.DIM}• List files in the current directory{Colors.RESET}")
    print(f"    {Colors.DIM}• Read the contents of package.json{Colors.RESET}")
    print(f"    {Colors.DIM}• Show my GitHub repositories{Colors.RESET}")
    print(f"    {Colors.DIM}• Create a new Python file called hello.py{Colors.RESET}")


async def main():
    """Main entry point."""
    parser = setup_argument_parser()
    args = parser.parse_args()

    try:
        # Setup logging - quiet by default, verbose only when requested
        if args.debug:
            log_level = "DEBUG"
        elif args.verbose:
            log_level = "INFO"
        else:
            # Default to ERROR level to suppress routine logs
            log_level = "ERROR"

        setup_logging(log_level, args.log_file)

        # Run environment validation unless skipped or in quiet mode
        if not args.skip_env_check:
            if args.verbose:
                logger.info("Running environment validation...")
            if not validate_and_report(verbose=args.verbose):
                sys.exit(1)

        # Create agent
        if args.verbose:
            logger.info(LogMessages.AGENT_INITIALIZING)
        agent = create_code_assistant(args.model)

        # Handle different operation modes
        if args.validate:
            await validate_configuration(agent)

        elif args.health_check:
            await run_health_check(agent, args.json)

        elif args.prompt:
            if args.verbose:
                logger.info(LogMessages.PROCESSING_SINGLE_PROMPT)
            # Use chat method for better error handling
            try:
                response = await agent.chat(args.prompt)
                result = {
                    "success": True,
                    "response": str(response),
                    "metadata": {"model": agent.model},
                }
                print_result(result, args.json, args.quiet)
            except Exception as e:
                result = {
                    "success": False,
                    "message": str(e),
                    "error_code": "STRANDS_ERROR",
                }
                print_result(result, args.json, args.quiet)

        elif args.interactive:
            await interactive_mode(agent)

        else:
            # Default: show help and enter interactive mode
            print(Messages.NO_OPERATION_SPECIFIED)
            print(Messages.USE_HELP_FOR_OPTIONS)
            await interactive_mode(agent)

    except Exception as e:
        logger.error(LogMessages.FATAL_ERROR.format(error=e), exc_info=True)
        handle_error(e, context="main")
        sys.exit(1)


if __name__ == "__main__":
    # Handle Ctrl+C cleanly without noisy traceback from asyncio.run in Python 3.12+
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        # Interactive mode already prints a goodbye message; exit with standard 130 code
        sys.exit(130)
    except asyncio.CancelledError:
        # Suppress asyncio cancellation traceback on interrupt
        sys.exit(130)
