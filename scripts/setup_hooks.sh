#!/bin/bash

# Claude Hooks Setup Script
# This script sets up the Claude hooks environment

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[HOOKS INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[HOOKS SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[HOOKS WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[HOOKS ERROR]${NC} $1"
}

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

log_info "Setting up Claude hooks environment..."
log_info "Project directory: $PROJECT_DIR"

# Check if we're in the right directory
if [ ! -d "$PROJECT_DIR/.claude/hooks" ]; then
    log_error ".claude/hooks directory not found. Please run this script from the project root."
    exit 1
fi

# Check for UV (required by hooks)
if command_exists uv; then
    log_success "UV is available"
else
    log_warning "UV not found. Installing UV..."
    if command_exists curl; then
        curl -LsSf https://astral.sh/uv/install.sh | sh
        export PATH="$HOME/.cargo/bin:$PATH"
        if command_exists uv; then
            log_success "UV installed successfully"
        else
            log_error "Failed to install UV. Please install manually: https://docs.astral.sh/uv/"
            exit 1
        fi
    else
        log_error "curl not found. Please install UV manually: https://docs.astral.sh/uv/"
        exit 1
    fi
fi

# Create required directories
log_info "Creating required directories..."
mkdir -p "$PROJECT_DIR/.claude/data/sessions"
mkdir -p "$PROJECT_DIR/logs"
log_success "Directories created"

# Make hook scripts executable
log_info "Making hook scripts executable..."
chmod +x "$PROJECT_DIR/.claude/hooks"/*.py
chmod +x "$PROJECT_DIR/.claude/hooks/utils/llm"/*.py
chmod +x "$PROJECT_DIR/.claude/hooks/utils/tts"/*.py
log_success "Hook scripts are now executable"

# Test hook dependencies
log_info "Testing hook dependencies..."

# Test notification hook
if uv run "$PROJECT_DIR/.claude/hooks/notification.py" --help >/dev/null 2>&1; then
    log_success "Notification hook is working"
else
    log_warning "Notification hook test failed (this is normal if dependencies are missing)"
fi

# Test session start hook
if uv run "$PROJECT_DIR/.claude/hooks/session_start.py" --help >/dev/null 2>&1; then
    log_success "Session start hook is working"
else
    log_warning "Session start hook test failed (this is normal if dependencies are missing)"
fi

# Check .env file configuration
ENV_FILE="$PROJECT_DIR/.env"
if [ -f "$ENV_FILE" ]; then
    log_info "Checking .env configuration..."
    
    # Check for hooks-related variables
    if grep -q "ENGINEER_NAME" "$ENV_FILE"; then
        log_success "ENGINEER_NAME found in .env"
    else
        log_warning "ENGINEER_NAME not found in .env (optional for personalized notifications)"
    fi
    
    if grep -q "ANTHROPIC_API_KEY" "$ENV_FILE"; then
        log_success "ANTHROPIC_API_KEY found in .env"
    else
        log_warning "ANTHROPIC_API_KEY not found in .env (needed for agent naming features)"
    fi
    
    if grep -q "ELEVENLABS_API_KEY\|OPENAI_API_KEY" "$ENV_FILE"; then
        log_success "TTS API key found in .env"
    else
        log_warning "No TTS API keys found in .env (TTS notifications will use offline pyttsx3)"
    fi
else
    log_error ".env file not found. Please create it first using setup_env.sh"
    exit 1
fi

# Create context files if they don't exist
log_info "Creating context files..."

# Create CONTEXT.md if it doesn't exist
if [ ! -f "$PROJECT_DIR/.claude/CONTEXT.md" ]; then
    cat > "$PROJECT_DIR/.claude/CONTEXT.md" << 'EOF'
# Project Context

This is a Code Assistant project with the following key components:

## Current Focus
- AI-powered code assistant using Strands Agents SDK
- GitHub integration via MCP server
- Secure file operations with comprehensive logging

## Architecture
- Agent: Core AI logic in `src/agent/`
- Tools: File and GitHub tools in `src/agent/tools/`
- Config: Settings and MCP configuration in `src/config/`
- Utils: Logging and error handling in `src/utils/`

## Recent Work
- Setting up Claude hooks for enhanced development experience
- Configuring TTS notifications and session management
- Implementing security validations for tool usage

## Next Steps
- Complete environment setup
- Test all integrations
- Deploy and validate functionality
EOF
    log_success "Created .claude/CONTEXT.md"
else
    log_info ".claude/CONTEXT.md already exists"
fi

# Create TODO.md if it doesn't exist
if [ ! -f "$PROJECT_DIR/.claude/TODO.md" ]; then
    cat > "$PROJECT_DIR/.claude/TODO.md" << 'EOF'
# TODO List

## Immediate Tasks
- [ ] Configure API keys for hooks (Anthropic, ElevenLabs/OpenAI)
- [ ] Test TTS notifications
- [ ] Validate security hooks are working
- [ ] Test GitHub MCP integration

## Development Tasks
- [ ] Add more comprehensive tests
- [ ] Improve error handling
- [ ] Add monitoring and metrics
- [ ] Documentation updates

## Future Enhancements
- [ ] Add more TTS voice options
- [ ] Implement custom agent personalities
- [ ] Add project-specific context templates
- [ ] Integrate with more development tools
EOF
    log_success "Created .claude/TODO.md"
else
    log_info ".claude/TODO.md already exists"
fi

# Test basic hook functionality
log_info "Testing basic hook functionality..."

# Test with minimal JSON input
echo '{"session_id": "test", "message": "test"}' | uv run "$PROJECT_DIR/.claude/hooks/notification.py" || true
echo '{"session_id": "test", "source": "startup"}' | uv run "$PROJECT_DIR/.claude/hooks/session_start.py" || true
echo '{"session_id": "test", "prompt": "test prompt"}' | uv run "$PROJECT_DIR/.claude/hooks/user_prompt_submit.py" || true

log_success "Basic hook functionality tested"

# Display summary
echo ""
log_success "Claude hooks setup complete!"
echo ""
echo "Hook Features Available:"
echo "🔒 Security: Blocks dangerous commands and .env file access"
echo "📝 Logging: Comprehensive logging of all tool usage and prompts"
echo "🎯 Context: Loads project context at session start"
echo "🔊 TTS: Voice notifications (configure API keys to enable)"
echo "🤖 Agent Naming: AI-generated agent names for sessions"
echo ""
echo "Configuration Files:"
echo "📁 Session Data: .claude/data/sessions/"
echo "📊 Logs: logs/"
echo "📖 Context: .claude/CONTEXT.md"
echo "📋 TODO: .claude/TODO.md"
echo ""
echo "Next Steps:"
echo "1. Add API keys to .env file for enhanced features:"
echo "   - ANTHROPIC_API_KEY for agent naming"
echo "   - ELEVENLABS_API_KEY or OPENAI_API_KEY for TTS"
echo ""
echo "2. Test the hooks by starting a Claude session"
echo ""
echo "3. Customize .claude/CONTEXT.md and .claude/TODO.md for your project"
echo ""
echo "For more information, see the hook documentation in .claude/hooks/"
