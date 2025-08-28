#!/bin/bash
# Migration script for code-assistant project modernization
# Run this script from the project root directory

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if we're in the right directory
check_project_root() {
    if [[ ! -f "pyproject.toml" ]] && [[ ! -f "requirements.txt" ]]; then
        log_error "This doesn't appear to be the code-assistant project root"
        log_error "Please run this script from the project root directory"
        exit 1
    fi
    log_info "Project root confirmed"
}

# Create backup
create_backup() {
    local backup_dir="backup_$(date +%Y%m%d_%H%M%S)"
    log_info "Creating backup in $backup_dir/"
    
    mkdir -p "$backup_dir"
    
    # Backup key files that will be modified
    [[ -f "pyproject.toml" ]] && cp "pyproject.toml" "$backup_dir/"
    [[ -f "requirements.txt" ]] && cp "requirements.txt" "$backup_dir/"
    [[ -f ".gitignore" ]] && cp ".gitignore" "$backup_dir/"
    [[ -f "pytest.ini" ]] && cp "pytest.ini" "$backup_dir/"
    [[ -d "utils" ]] && cp -r "utils" "$backup_dir/"
    [[ -d "sample_py_app" ]] && cp -r "sample_py_app" "$backup_dir/"
    [[ -d "sample_ts_app" ]] && cp -r "sample_ts_app" "$backup_dir/"
    [[ -d "show" ]] && cp -r "show" "$backup_dir/" 2>/dev/null || true
    
    log_success "Backup created in $backup_dir/"
    echo "$backup_dir" > .backup_location
}

# Phase 1: Cleanup and structural changes
phase1_cleanup() {
    log_info "=== PHASE 1: CLEANUP AND MOVES ==="
    
    # Create missing __init__.py files
    log_info "Adding missing __init__.py files..."
    touch src/__init__.py
    [[ ! -f "src/agent/__init__.py" ]] && touch src/agent/__init__.py
    [[ ! -f "src/agent/tools/__init__.py" ]] && touch src/agent/tools/__init__.py
    [[ ! -f "src/config/__init__.py" ]] && touch src/config/__init__.py
    [[ ! -f "src/utils/__init__.py" ]] && touch src/utils/__init__.py
    [[ ! -f "tests/__init__.py" ]] && touch tests/__init__.py
    
    # Merge utils directories if dual utils exist
    if [[ -d "utils" ]] && [[ -d "src/utils" ]]; then
        log_info "Merging duplicate utils directories..."
        
        # Copy files from root utils to src/utils if they don't exist
        for file in utils/*; do
            if [[ -f "$file" ]]; then
                filename=$(basename "$file")
                if [[ ! -f "src/utils/$filename" ]]; then
                    log_info "Moving $file to src/utils/"
                    cp "$file" "src/utils/"
                else
                    log_warning "File src/utils/$filename already exists, skipping"
                fi
            fi
        done
        
        # Remove the root utils directory
        log_info "Removing duplicate utils directory..."
        rm -rf utils/
    elif [[ -d "utils" ]] && [[ ! -d "src/utils" ]]; then
        log_info "Moving utils/ to src/utils/..."
        mv utils src/utils
    fi
    
    # Remove stray virtualenv directories
    if [[ -d "show" ]]; then
        log_info "Removing stray virtualenv directory 'show/'..."
        rm -rf show/
    fi
    
    # Move sample apps to examples
    log_info "Creating examples directory structure..."
    mkdir -p examples/python examples/typescript
    
    if [[ -d "sample_py_app" ]]; then
        log_info "Moving sample_py_app to examples/python/..."
        mv sample_py_app/* examples/python/ 2>/dev/null || true
        rmdir sample_py_app 2>/dev/null || true
    fi
    
    if [[ -d "sample_ts_app" ]]; then
        log_info "Moving sample_ts_app to examples/typescript/..."
        mv sample_ts_app/* examples/typescript/ 2>/dev/null || true
        rmdir sample_ts_app 2>/dev/null || true
    fi
    
    # Create docs directory if it doesn't exist
    [[ ! -d "docs" ]] && mkdir -p docs
    
    log_success "Phase 1 cleanup completed"
}

# Phase 2: Install uv and setup tooling
phase2_tooling() {
    log_info "=== PHASE 2: TOOLING SETUP ==="
    
    # Check if uv is installed
    if ! command -v uv &> /dev/null; then
        log_info "Installing uv..."
        curl -LsSf https://astral.sh/uv/install.sh | sh
        source ~/.bashrc 2>/dev/null || source ~/.zshrc 2>/dev/null || true
        export PATH="$HOME/.cargo/bin:$PATH"
    else
        log_info "uv is already installed"
    fi
    
    # Initialize uv project if no uv.lock exists
    if [[ ! -f "uv.lock" ]]; then
        log_info "Initializing uv project..."
        uv init --no-readme --no-pin-python
    fi
    
    # Replace configuration files
    log_info "Installing new configuration files..."
    
    # Backup existing files and install new ones
    [[ -f "pyproject.toml" ]] && mv pyproject.toml pyproject.toml.backup
    [[ -f ".gitignore" ]] && mv .gitignore .gitignore.backup
    
    # Install new config files (assuming they were created with .new extension)
    mv pyproject.toml.new pyproject.toml
    mv .pre-commit-config.yaml.new .pre-commit-config.yaml
    mv .ruff.toml.new .ruff.toml
    mv Makefile.new Makefile
    mv .gitignore.new .gitignore
    mv .env.example.new .env.example
    
    # Create GitHub Actions directory and workflow
    mkdir -p .github/workflows
    mv .github/workflows/ci.yml.new .github/workflows/ci.yml
    
    # Sync dependencies with uv
    log_info "Syncing dependencies with uv..."
    uv sync
    
    # Install pre-commit hooks
    log_info "Installing pre-commit hooks..."
    uv run pre-commit install
    
    log_success "Phase 2 tooling setup completed"
}

# Phase 3: Python version alignment
phase3_version_alignment() {
    log_info "=== PHASE 3: VERSION ALIGNMENT ==="
    
    # Set Python version
    log_info "Setting Python version to 3.12..."
    echo "3.12" > .python-version
    
    # Update virtual environment if needed
    if [[ -d ".venv" ]]; then
        log_info "Recreating virtual environment with correct Python version..."
        rm -rf .venv
        uv sync
    fi
    
    # Update Dockerfile if it exists
    if [[ -f "Dockerfile" ]]; then
        log_info "Updating Dockerfile Python version..."
        sed -i.backup 's/python:[0-9]\+\.[0-9]\+/python:3.12/g' Dockerfile
    fi
    
    log_success "Phase 3 version alignment completed"
}

# Phase 4: CLI entry points
phase4_cli_setup() {
    log_info "=== PHASE 4: CLI ENTRY POINTS ==="
    
    # Ensure scripts directory exists and has proper permissions
    [[ ! -d "scripts" ]] && mkdir -p scripts
    
    # Make sure run_agent.py is executable
    if [[ -f "scripts/run_agent.py" ]]; then
        chmod +x scripts/run_agent.py
        log_info "Made scripts/run_agent.py executable"
    fi
    
    # Create a simple wrapper script if main.py exists at root
    if [[ -f "main.py" ]] && [[ -f "scripts/run_agent.py" ]]; then
        log_warning "Both main.py and scripts/run_agent.py exist"
        log_info "Consider removing main.py and using scripts/run_agent.py as primary CLI"
    fi
    
    log_success "Phase 4 CLI setup completed"
}

# Phase 5: CI enablement
phase5_ci() {
    log_info "=== PHASE 5: CI ENABLEMENT ==="
    
    # The CI workflow was already created in Phase 2
    log_info "GitHub Actions CI workflow is ready"
    log_info "Workflow will run on next push to main/develop branch"
    
    # Run a local CI simulation
    log_info "Running local CI simulation..."
    
    # Format check
    if uv run ruff format --check . &>/dev/null; then
        log_success "✓ Format check passed"
    else
        log_warning "✗ Format check failed - run 'make fmt' to fix"
    fi
    
    # Lint check
    if uv run ruff check . &>/dev/null; then
        log_success "✓ Lint check passed"
    else
        log_warning "✗ Lint check failed - run 'make lint' to see issues"
    fi
    
    # Type check (if mypy succeeds)
    if uv run mypy . &>/dev/null; then
        log_success "✓ Type check passed"
    else
        log_warning "✗ Type check failed - run 'make type' to see issues"
    fi
    
    # Test run
    if uv run pytest --tb=no -q &>/dev/null; then
        log_success "✓ Tests passed"
    else
        log_warning "✗ Tests failed - run 'make test' to see details"
    fi
    
    log_success "Phase 5 CI enablement completed"
}

# Final verification
final_verification() {
    log_info "=== FINAL VERIFICATION ==="
    
    # Check that key files exist
    local missing_files=()
    local required_files=(
        "pyproject.toml"
        ".pre-commit-config.yaml" 
        ".ruff.toml"
        "Makefile"
        ".github/workflows/ci.yml"
        "src/__init__.py"
        "uv.lock"
    )
    
    for file in "${required_files[@]}"; do
        if [[ ! -f "$file" ]]; then
            missing_files+=("$file")
        fi
    done
    
    if [[ ${#missing_files[@]} -eq 0 ]]; then
        log_success "All required files are present"
    else
        log_error "Missing files: ${missing_files[*]}"
        return 1
    fi
    
    # Check that old files are removed/moved
    local unwanted_files=(
        "requirements.txt"
        "utils/"
        "sample_py_app/"
        "sample_ts_app/"
        "show/"
    )
    
    for file in "${unwanted_files[@]}"; do
        if [[ -e "$file" ]]; then
            log_warning "Old file/directory still exists: $file"
        fi
    done
    
    log_success "Migration verification completed"
}

# Main execution
main() {
    log_info "Starting code-assistant project migration..."
    log_info "This will modernize the project structure and tooling"
    
    # Confirm before proceeding
    read -p "Do you want to proceed with the migration? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "Migration cancelled"
        exit 0
    fi
    
    check_project_root
    create_backup
    
    # Execute phases
    phase1_cleanup
    git add -A && git commit -m "Phase 1: Cleanup and structural reorganization" || true
    
    phase2_tooling  
    git add -A && git commit -m "Phase 2: Modern tooling setup with uv, ruff, pre-commit" || true
    
    phase3_version_alignment
    git add -A && git commit -m "Phase 3: Python version alignment to 3.12" || true
    
    phase4_cli_setup
    git add -A && git commit -m "Phase 4: CLI entry points setup" || true
    
    phase5_ci
    git add -A && git commit -m "Phase 5: GitHub Actions CI workflow added" || true
    
    final_verification
    
    log_success "Migration completed successfully!"
    log_info "Next steps:"
    echo "  1. Run 'make dev-setup' to complete development environment setup"
    echo "  2. Run 'make check' to verify everything works"
    echo "  3. Push changes to trigger CI pipeline"
    echo "  4. Update README.md with new workflow instructions"
    
    if [[ -f ".backup_location" ]]; then
        backup_location=$(cat .backup_location)
        log_info "Backup location: $backup_location"
        log_info "You can remove the backup after verifying everything works"
    fi
}

# Run main function
main "$@"