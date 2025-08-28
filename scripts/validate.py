#!/usr/bin/env python3
"""
Code Assistant - Import and Environment Validation Script (Optimized)

This script validates the project environment by dynamically checking dependencies
from pyproject.toml and verifying the package structure.
"""

import argparse
import importlib.util
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import as_completed
from pathlib import Path
from typing import Any


class ValidationConfig:
    """Configuration for validation script."""

    SRC_DIRECTORY = "src"
    PYPROJECT_FILE = "pyproject.toml"

    # Core modules that must import successfully
    CRITICAL_MODULES = [
        "src.agent.code_agent",
        "src.agent.tools.file_tools",
        "src.config.settings",
        "src.utils.logger",
        "src.utils.error_handler",
        "src.auth.token_resolver",
    ]

    # Essential __init__.py files for package structure
    REQUIRED_INIT_FILES = [
        "src/__init__.py",
        "src/agent/__init__.py",
        "src/agent/tools/__init__.py",
        "src/config/__init__.py",
        "src/utils/__init__.py",
        "src/auth/__init__.py",
        "src/auth/clients/__init__.py",
        "src/auth/flows/__init__.py",
    ]


def setup_python_path() -> Path:
    """Setup Python path and return project root."""
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    return project_root


def load_dependencies_from_pyproject(project_root: Path) -> list[str]:
    """Load dependencies from pyproject.toml."""
    pyproject_path = project_root / ValidationConfig.PYPROJECT_FILE
    if not pyproject_path.exists():
        return []

    try:
        with open(pyproject_path, "rb") as f:
            data = tomllib.load(f)

        deps = data.get("project", {}).get("dependencies", [])
        # Extract package names (remove version specifiers)
        return [dep.split(">=")[0].split("==")[0].split("~=")[0] for dep in deps]
    except Exception:
        return []


def check_module_import(module_name: str) -> tuple[str, bool, str | None]:
    """Check if a module can be imported. Returns (module_name, success, error)."""
    try:
        # Use importlib.util for more efficient checking
        spec = importlib.util.find_spec(module_name)
        if spec is None:
            return module_name, False, "Module not found"

        # Actually import to catch initialization errors
        importlib.import_module(module_name)
        return module_name, True, None
    except Exception as e:
        return module_name, False, str(e)


def validate_dependencies_parallel(project_root: Path) -> tuple[bool, dict[str, Any]]:
    """Validate dependencies from pyproject.toml in parallel."""
    print("⚙️  Validating environment dependencies...")

    dependencies = load_dependencies_from_pyproject(project_root)
    if not dependencies:
        print("❌ No dependencies found in pyproject.toml")
        return False, {"error": "No dependencies found"}

    results: dict[str, Any] = {
        "available": [],
        "missing": [],
        "total": len(dependencies),
    }

    # Use ThreadPoolExecutor for parallel checking
    with ThreadPoolExecutor(max_workers=8) as executor:
        # Submit all dependency checks
        future_to_dep = {
            executor.submit(check_module_import, dep.replace("-", "_")): dep
            for dep in dependencies
        }

        for future in as_completed(future_to_dep):
            dep = future_to_dep[future]
            _, success, error = future.result()

            if success:
                print(f"✅ {dep}")
                results["available"].append(dep)
            else:
                print(f"❌ {dep}: {error or 'Import failed'}")
                results["missing"].append(dep)

    success_rate = (
        len(results["available"]) / results["total"] if results["total"] > 0 else 1.0
    )
    print(
        f"\n📊 Dependency validation: {len(results['available'])}/{results['total']} available ({success_rate:.1%})"
    )

    return len(results["missing"]) == 0, results


def validate_module_imports_parallel() -> tuple[bool, dict[str, Any]]:
    """Validate critical project modules in parallel."""
    print("\n📦 Validating project module imports...")

    results: dict[str, Any] = {
        "successful": [],
        "failed": [],
        "total": len(ValidationConfig.CRITICAL_MODULES),
    }

    with ThreadPoolExecutor(max_workers=4) as executor:
        future_to_module = {
            executor.submit(check_module_import, module): module
            for module in ValidationConfig.CRITICAL_MODULES
        }

        for future in as_completed(future_to_module):
            module = future_to_module[future]
            _, success, error = future.result()

            if success:
                print(f"✅ {module}")
                results["successful"].append(module)
            else:
                print(f"❌ {module}: {error}")
                results["failed"].append((module, error))

    success_rate = len(results["successful"]) / results["total"]
    print(
        f"\n📊 Import validation: {len(results['successful'])}/{results['total']} successful ({success_rate:.1%})"
    )

    return len(results["failed"]) == 0, results


def validate_agent_initialization() -> tuple[bool, str]:
    """Validate that the main agent class can be instantiated."""
    print("\n🤖 Validating agent initialization...")

    try:
        from src.agent.code_agent import CodeAssistantAgent

        # Test agent creation
        agent = CodeAssistantAgent()
        print("✅ Agent creation: SUCCESS")

        # Test basic agent properties
        required_attrs = ["settings", "file_tools"]
        missing_attrs = [attr for attr in required_attrs if not hasattr(agent, attr)]

        if not missing_attrs:
            print("✅ Agent initialization: SUCCESS")
            return True, "Agent validation successful"
        else:
            error_msg = f"Agent missing required attributes: {missing_attrs}"
            print(f"❌ Agent validation: FAILED - {error_msg}")
            return False, error_msg

    except Exception as e:
        error_msg = f"Agent initialization failed: {e}"
        print(f"❌ Agent validation: FAILED - {error_msg}")
        return False, error_msg


def validate_package_structure_dynamic(project_root: Path) -> tuple[bool, list[str]]:
    """Dynamically validate package structure by scanning src directory."""
    print("\n📁 Validating package structure...")

    src_path = project_root / ValidationConfig.SRC_DIRECTORY
    if not src_path.exists():
        return False, [f"{ValidationConfig.SRC_DIRECTORY} directory not found"]

    # Find all Python package directories (containing .py files)
    package_dirs = set()
    for py_file in src_path.rglob("*.py"):
        if "__pycache__" not in py_file.parts:
            package_dirs.add(py_file.parent)

    missing_inits = []
    for pkg_dir in sorted(package_dirs):
        init_file = pkg_dir / "__init__.py"
        relative_path = init_file.relative_to(project_root)

        if init_file.exists():
            print(f"✅ {relative_path}")
        else:
            print(f"❌ {relative_path} missing")
            missing_inits.append(str(relative_path))

    total_packages = len(package_dirs)
    print(
        f"\n📊 Package structure: {total_packages - len(missing_inits)}/{total_packages} packages valid"
    )

    return len(missing_inits) == 0, missing_inits


def run_validation_suite() -> tuple[bool, dict[str, Any]]:
    """Run all validations and return comprehensive results."""
    project_root = setup_python_path()

    validation_results = {}

    # Run all validations
    env_ok, env_results = validate_dependencies_parallel(project_root)
    validation_results["environment"] = {"passed": env_ok, "details": env_results}

    structure_ok, missing_files = validate_package_structure_dynamic(project_root)
    validation_results["structure"] = {"passed": structure_ok, "details": missing_files}

    imports_ok, import_results = validate_module_imports_parallel()
    validation_results["imports"] = {"passed": imports_ok, "details": import_results}

    agent_ok, agent_message = validate_agent_initialization()
    validation_results["agent"] = {"passed": agent_ok, "details": agent_message}

    all_passed = all(result["passed"] for result in validation_results.values())

    return all_passed, validation_results


def print_validation_summary(
    all_passed: bool, validation_results: dict[str, Any]
) -> None:
    """Print comprehensive validation summary."""
    print("\n" + "=" * 50)
    print("📋 VALIDATION SUMMARY")
    print("=" * 50)

    status_map = {
        "environment": (
            "⚙️  Dependencies:",
            validation_results["environment"]["passed"],
        ),
        "structure": ("📁 Pkg Structure:", validation_results["structure"]["passed"]),
        "imports": ("📦 Module Imports:", validation_results["imports"]["passed"]),
        "agent": ("🤖 Agent Init:", validation_results["agent"]["passed"]),
    }

    for label, passed in status_map.values():
        print(f"{label:<16} {'✅ PASS' if passed else '❌ FAIL'}")

    print("-" * 50)
    print(
        f"🎯 Overall: {'✅ ALL VALIDATIONS PASSED' if all_passed else '❌ SOME VALIDATIONS FAILED'}"
    )

    if not all_passed:
        print("\n🔧 Issues to fix:")
        env_details = validation_results["environment"]["details"]
        import_details = validation_results["imports"]["details"]

        if not validation_results["environment"]["passed"] and "missing" in env_details:
            print(
                f"  • Install missing dependencies: {', '.join(env_details['missing'])}"
            )

        if not validation_results["structure"]["passed"]:
            missing_files = validation_results["structure"]["details"]
            print(
                f"  • Create missing __init__.py files: {', '.join(missing_files[:3])}..."
            )

        if not validation_results["imports"]["passed"] and "failed" in import_details:
            print(f"  • Fix {len(import_details['failed'])} import issues")

        if not validation_results["agent"]["passed"]:
            print(
                f"  • Fix agent initialization: {validation_results['agent']['details']}"
            )


def main() -> int:
    """Main entry point with argument parsing."""
    parser = argparse.ArgumentParser(
        description="Code Assistant validation script (optimized)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--imports-only", action="store_true", help="Only validate imports"
    )
    parser.add_argument(
        "--agent-only", action="store_true", help="Only validate agent initialization"
    )
    parser.add_argument(
        "--env-only", action="store_true", help="Only validate environment dependencies"
    )
    parser.add_argument(
        "--structure-only", action="store_true", help="Only validate package structure"
    )
    parser.add_argument(
        "--fast", action="store_true", help="Skip agent initialization (faster)"
    )

    args = parser.parse_args()

    project_root = setup_python_path()

    # Handle specific validation requests
    if args.imports_only:
        print("🔍 Code Assistant - Import Validation\n")
        imports_ok, _ = validate_module_imports_parallel()
        return 0 if imports_ok else 1

    if args.agent_only:
        print("🔍 Code Assistant - Agent Validation\n")
        agent_ok, _ = validate_agent_initialization()
        return 0 if agent_ok else 1

    if args.env_only:
        print("🔍 Code Assistant - Environment Validation\n")
        env_ok, _ = validate_dependencies_parallel(project_root)
        return 0 if env_ok else 1

    if args.structure_only:
        print("🔍 Code Assistant - Package Structure Validation\n")
        structure_ok, _ = validate_package_structure_dynamic(project_root)
        return 0 if structure_ok else 1

    # Run comprehensive validation
    print("🔍 Code Assistant - Comprehensive Validation\n")

    all_passed, validation_results = run_validation_suite()
    print_validation_summary(all_passed, validation_results)

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
