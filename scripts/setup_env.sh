#!/bin/bash

# Code Agent Environment Setup Script
# Interactive setup for the Code Agent development environment

set -e  # Exit on any error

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

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Prompt for user input with default value
prompt_with_default() {
    local prompt="$1"
    local default="$2"
    local value
    
    if [ -n "$default" ]; then
        read -p "$prompt [$default]: " value
        echo "${value:-$default}"
    else
        read -p "$prompt: " value
        echo "$value"
    fi
}

# Check if uv is installed
check_uv() {
    if ! command_exists uv; then
        log_error "uv is not installed. Please install it first:"
        echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
        echo "  Then restart your shell and run this script again."
        exit 1
    fi
    log_success "uv is available"
}

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

log_info "Setting up Code Agent development environment..."
log_info "Project directory: $PROJECT_DIR"

# Check Python version
log_info "Checking Python version..."
if command_exists python3; then
    PYTHON_VERSION=$(python3 -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
    log_info "Found Python $PYTHON_VERSION"
    
    # Check if Python version is 3.8+
    if python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)"; then
        log_success "Python version is compatible (3.8+)"
    else
        log_error "Python 3.8+ is required. Current version: $PYTHON_VERSION"
        exit 1
    fi
else
    log_error "Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if we're in the right directory
if [ \! -f "$PROJECT_DIR/pyproject.toml" ]; then
    log_error "pyproject.toml not found. Please run this script from the project root."
    exit 1
fi

# Check uv installation
check_uv

# Ensure clean uv environment
log_info "Setting up clean uv environment..."
cd "$PROJECT_DIR"

# Install dependencies with uv
log_info "Installing Python dependencies with uv..."
uv sync
log_success "Dependencies installed successfully with uv"

# Interactive environment setup
setup_environment() {
    local env_file="$PROJECT_DIR/.env"
    local env_example="$PROJECT_DIR/.env.example"
    
    echo ""
    log_info "🔧 Environment Configuration Setup"
    echo "────────────────────────────────────────────────────"
    
    # Create .env from example if it doesn't exist
    if [ ! -f "$env_file" ]; then
        if [ -f "$env_example" ]; then
            cp "$env_example" "$env_file"
            log_info "Created .env file from template"
        else
            touch "$env_file"
            log_info "Created new .env file"
        fi
    fi
    
    echo ""
    echo "Let's configure your environment variables:"
    echo ""
    
    # AWS Configuration
    echo "🔹 AWS Configuration (for Bedrock/Claude access):"
    
    # Check if AWS credentials are already valid
    if aws sts get-caller-identity >/dev/null 2>&1; then
        log_success "AWS credentials are already configured and valid"
        # Set region if not already set in .env
        if ! grep -q "AWS_DEFAULT_REGION" "$env_file" 2>/dev/null; then
            echo "AWS_DEFAULT_REGION=ap-southeast-2" >> "$env_file"
        fi
    else
        log_warning "AWS credentials not found or invalid"
        echo ""
        echo "   Please run the following command to authenticate:"
        echo "   aws sso login --profile wealth-dev-au"
        echo ""
        echo "   Then run 'make setup' again to continue."
        echo ""
        exit 1
    fi
    
    echo ""
    # GitHub Configuration
    echo "🔹 GitHub Configuration:"
    echo "   You have two options for GitHub authentication:"
    echo ""
    echo "   Option 1: Personal Access Token (PAT)"
    echo "   - Create one at: https://github.com/settings/tokens"
    echo "   - Required scopes: repo, read:user, read:org"
    echo "   - Add to .env file: GITHUB_PAT=your_token_here"
    echo ""
    echo "   Option 2: OAuth Flow (recommended)"
    echo "   - Run: make oauth-github"
    echo "   - This will open your browser for secure authentication"
    echo ""
    
    echo ""
    # Optional configurations
    echo "🔹 Optional Configuration (.env file):"
    echo "   AGENT_MODEL=anthropic.claude-3-5-sonnet-20241022-v2:0"
    echo "   GITHUB_MCP_URL=http://localhost:8000/mcp/"
    echo "   AWS_DEFAULT_REGION=ap-southeast-2"
    
    echo ""
    log_success "Environment configuration complete!"
    log_info "You can edit .env file later to update these values"
    echo ""
}

# Call environment setup
setup_environment

# Create necessary directories
log_info "Creating necessary directories..."
mkdir -p "$PROJECT_DIR/logs"
mkdir -p "$PROJECT_DIR/data"
mkdir -p "$PROJECT_DIR/playground"
log_success "Directories created"

# Check Git configuration
if command_exists git; then
    log_info "Git is available"
    
    # Initialize git repository if not already initialized
    if [ \! -d "$PROJECT_DIR/.git" ]; then
        log_info "Initializing Git repository..."
        cd "$PROJECT_DIR"
        git init
        git add .
        git commit -m "Initial commit: Code Agent project setup"
        log_success "Git repository initialized"
    else
        log_info "Git repository already initialized"
    fi
else
    log_warning "Git not found. Version control features will not be available."
fi

# Run tests to verify setup
log_info "Running basic validation..."
cd "$PROJECT_DIR"

# Quick syntax check
if uv run --no-project python -c "import sys; sys.path.insert(0, 'src'); import agent.code_agent; print('✅ Basic import successful')"; then
    log_success "Basic validation passed"
else
    log_warning "Basic validation failed - check your configuration"
fi

# Setup Claude hooks if directory exists
if [ -d "$PROJECT_DIR/.claude/hooks" ]; then
    log_info "Setting up Claude hooks..."
    if [ -f "$PROJECT_DIR/scripts/setup_hooks.sh" ]; then
        chmod +x "$PROJECT_DIR/scripts/setup_hooks.sh"
        "$PROJECT_DIR/scripts/setup_hooks.sh"
    else
        log_warning "setup_hooks.sh not found, skipping hooks setup"
    fi
else
    log_info "No Claude hooks directory found, skipping hooks setup"
fi

# Display next steps
echo ""
log_success "🎉 Environment setup complete!"
echo ""
echo "────────────────────────────────────────────────────"
echo "🚀 Next steps:"
echo ""
echo "1. Set up GitHub authentication (choose one):"
echo "   Option A: OAuth (recommended)"
echo "     make oauth-github"
echo ""
echo "   Option B: Personal Access Token"
echo "     - Get token: https://github.com/settings/tokens"
echo "     - Add to .env: GITHUB_PAT=your_token_here"
echo ""
echo "2. Run the Code Agent:"
echo "   make run"
echo ""
echo "3. Development commands:"
echo "   make test          # Run tests"
echo "   make lint          # Format and lint code"
echo "   make type          # Run type checking"
echo ""
echo "💡 Tips:"
echo "   - Edit .env file anytime to update configuration"
echo "   - Use 'make oauth-check' to verify authentication"
echo "   - Check README.md for detailed documentation"
echo ""
echo "────────────────────────────────────────────────────"