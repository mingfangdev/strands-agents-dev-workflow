#!/usr/bin/env python3
"""
Environment validation utilities for code assistant.

Provides early validation of required environment variables and credentials
before agent startup to give users clear, actionable error messages.
"""

import os
import subprocess
from typing import Any

import boto3  # type: ignore
from botocore.exceptions import NoCredentialsError  # type: ignore
from botocore.exceptions import ProfileNotFound  # type: ignore

from .logger import get_logger

logger = get_logger(__name__)


class ValidationError(Exception):
    """Custom exception for environment validation errors."""

    def __init__(self, message: str, suggestions: list[str] | None = None):
        super().__init__(message)
        self.suggestions = suggestions or []


class EnvironmentValidator:
    """Validates environment setup for code assistant."""

    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.suggestions: list[str] = []

    def validate_aws_credentials(self, verbose: bool = True) -> bool:
        """Validate AWS credentials for Bedrock access."""
        try:
            # Try to create a boto3 session
            session = boto3.Session()
            credentials = session.get_credentials()

            if not credentials:
                            self.errors.append("❌ AWS credentials not found")
            self.suggestions.extend(
                [
                    "Run 'aws sso login --profile freedom' to authenticate with AWS SSO",
                    "Set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables",
                    "Configure AWS CLI with 'aws configure sso'",
                ]
            )
                return False

            # Test credentials by calling STS
            sts = session.client("sts")
            identity = sts.get_caller_identity()

            if verbose:
                logger.info(
                    f"✅ AWS credentials valid - Account: {identity.get('Account')}, User: {identity.get('Arn')}"
                )
            return True

        except NoCredentialsError:
            self.errors.append("❌ AWS credentials not configured")
            self.suggestions.extend(
                [
                    "Run 'aws sso login --profile freedom' to authenticate with AWS SSO",
                    "Set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables",
                    "Configure AWS CLI with 'aws configure sso'",
                ]
            )
            return False
        except ProfileNotFound as e:
            self.errors.append(f"❌ AWS profile '{e.profile}' not found")
            self.suggestions.extend(
                [
                    "Run 'aws sso login --profile freedom' to authenticate with AWS SSO",
                    "Check available profiles with 'aws configure list-profiles'",
                    "Set AWS_PROFILE environment variable to a valid profile",
                ]
            )
            return False
        except Exception as e:
            self.errors.append(f"❌ AWS configuration error: {str(e)}")
                            self.suggestions.extend(
                    [
                        "Run 'aws sso login --profile wealth-dev-au' to authenticate with AWS SSO",
                        "Check your AWS configuration with 'aws sts get-caller-identity'",
                        "Verify AWS_DEFAULT_REGION is set (try 'ap-southeast-2')",
                    ]
                )
            return False

    def validate_aws_region(self, verbose: bool = True) -> bool:
        """Validate AWS region is configured (optional - defaults to ap-southeast-2)."""
        # Check explicit environment variables first
        region = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION")

        if not region:
            # Try to get from boto3 session
            try:
                session = boto3.Session()
                region = session.region_name
            except Exception:
                pass

        # Use default if still not found
        if not region:
            region = "ap-southeast-2"
            if verbose:
                logger.info(f"✅ AWS region defaulted to: {region}")
        else:
            if verbose:
                logger.info(f"✅ AWS region configured: {region}")

        return True  # Always return True since we have a default

    def validate_github_credentials(self, verbose: bool = True) -> bool:
        """Validate GitHub credentials (optional - for GitHub integration only)."""
        github_pat = os.getenv("GITHUB_PAT")

        if not github_pat:
            # Try to get from gh CLI
            try:
                result = subprocess.run(
                    ["gh", "auth", "token"], capture_output=True, text=True, timeout=5
                )
                if result.returncode == 0 and result.stdout.strip():
                    if verbose:
                        logger.info("✅ GitHub credentials available via gh CLI")
                    return True
            except (subprocess.TimeoutExpired, FileNotFoundError):
                pass

            if verbose:
                logger.info(
                    "ℹ️  GitHub credentials not configured (GitHub features will be unavailable)"
                )
            return True  # Not critical - return True but note limitation

        if verbose:
            logger.info("✅ GitHub PAT configured")
        return True

    def validate_model_configuration(self, verbose: bool = True) -> bool:
        """Validate AI model configuration."""
        model = os.getenv("AGENT_MODEL", "anthropic.claude-3-5-sonnet-20241022-v2:0")

        if not model.startswith("anthropic."):
            self.warnings.append(f"⚠️  Using non-Anthropic model: {model}")
            self.suggestions.append(
                "Consider using 'anthropic.claude-3-5-sonnet-20241022-v2:0' for best results"
            )

        if verbose:
            logger.info(f"✅ Model configured: {model}")
        return True

    def validate_mcp_configuration(self, verbose: bool = True) -> bool:
        """Validate MCP server configuration (optional - defaults to GitHub Copilot MCP)."""
        github_mcp_url = os.getenv("GITHUB_MCP_URL")

        if not github_mcp_url:
            if verbose:
                logger.info("✅ GitHub MCP URL using default (GitHub Copilot MCP)")
        else:
            if verbose:
                logger.info(f"✅ GitHub MCP URL configured: {github_mcp_url}")

        return True  # Always return True since we have a default

    def run_full_validation(self, verbose: bool = True) -> tuple[bool, dict[str, Any]]:
        """Run complete environment validation."""
        if verbose:
            logger.info("🔍 Running environment validation...")

        # Reset state
        self.errors.clear()
        self.warnings.clear()
        self.suggestions.clear()

        # Run all validations
        validations = [
            (
                "AWS Credentials",
                lambda: self.validate_aws_credentials(verbose),
            ),  # Critical
            (
                "AWS Region",
                lambda: self.validate_aws_region(verbose),
            ),  # Always passes with default
            (
                "GitHub Credentials",
                lambda: self.validate_github_credentials(verbose),
            ),  # Optional
            (
                "Model Configuration",
                lambda: self.validate_model_configuration(verbose),
            ),  # Always passes with default
            (
                "MCP Configuration",
                lambda: self.validate_mcp_configuration(verbose),
            ),  # Optional
        ]

        results = {}
        critical_failure = False

        for name, validator in validations:
            try:
                success = validator()
                results[name] = success
                # Only AWS Credentials is truly critical
                if name == "AWS Credentials" and not success:
                    critical_failure = True
            except Exception as e:
                logger.error(f"Validation error for {name}: {e}")
                results[name] = False
                self.errors.append(f"❌ {name} validation failed: {str(e)}")
                # Only AWS Credentials failure is critical
                if name == "AWS Credentials":
                    critical_failure = True

        # Generate summary
        total_checks = len(validations)
        passed_checks = sum(1 for success in results.values() if success)

        if verbose:
            logger.info(
                f"📊 Validation complete: {passed_checks}/{total_checks} checks passed"
            )

        return not critical_failure, {
            "passed": passed_checks,
            "total": total_checks,
            "critical_failure": critical_failure,
            "results": results,
            "errors": self.errors,
            "warnings": self.warnings,
            "suggestions": self.suggestions,
        }

    def print_validation_report(self, results: dict[str, Any]) -> None:
        """Print a formatted validation report."""
        print("\n")
        print("🤖 Code Assistant - Environment Check")
        print("─" * 50)

        # Check if we have critical failures
        if results["critical_failure"]:
            print("\n❌ Setup incomplete - AWS credentials required")
            print("\n🔧 Quick fix:")
            print("   aws sso login --profile wealth-dev-au")
            print("   Or set: AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY")
            print("\n💡 Need help? Check the README for setup instructions")
        else:
            print("\n✅ Ready to go! Your environment is configured")

            # Show what's working
            working_features = []
            missing_features = []

            for check, success in results["results"].items():
                if check == "AWS Credentials":
                    working_features.append("🔑 AWS Bedrock access")
                elif check == "AWS Region":
                    working_features.append("🌏 ap-southeast-2 region")
                elif check == "Model Configuration":
                    working_features.append("🧠 Claude 3.5 Sonnet")
                elif check == "MCP Configuration":
                    working_features.append("⚡ GitHub MCP integration")
                elif check == "GitHub Credentials" and success:
                    working_features.append("🐙 GitHub authentication")
                elif check == "GitHub Credentials" and not success:
                    missing_features.append("GitHub authentication (optional)")

            if working_features:
                print("\n📦 Active Settings:")
                for feature in working_features:
                    print(f"   {feature}")

            if missing_features:
                print("\n🔗 Available upgrades:")
                for feature in missing_features:
                    print(f"   • {feature} - set GITHUB_PAT or run 'gh auth login'")

        print("\n" + "─" * 50)
        if results["critical_failure"]:
            print("❌ Cannot start - please fix AWS credentials first")
        else:
            print("🚀 Ready to start! Run: make run")
        print()


def validate_environment() -> tuple[bool, dict[str, Any]]:
    """Convenience function to run environment validation."""
    validator = EnvironmentValidator()
    return validator.run_full_validation()


def validate_and_report(verbose: bool = True) -> bool:
    """Run validation and print report. Returns True if can proceed."""
    validator = EnvironmentValidator()
    can_proceed, results = validator.run_full_validation(verbose=verbose)
    if verbose:
        validator.print_validation_report(results)
    elif not can_proceed:
        # Always show critical errors even in quiet mode
        print("❌ Setup incomplete - AWS credentials required")
        print("🔧 Quick fix: aws sso login --profile wealth-dev-au")
    return can_proceed
