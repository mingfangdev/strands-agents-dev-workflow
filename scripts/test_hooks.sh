#!/bin/bash

# Claude Hooks Test Script
# This script tests the functionality of Claude hooks

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() {
    echo -e "${BLUE}[TEST INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[TEST SUCCESS]${NC} $1"
}

log_error() {
    echo -e "${RED}[TEST ERROR]${NC} $1"
}

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

log_info "Testing Claude hooks functionality..."

# Test 1: Notification hook
log_info "Testing notification hook..."
echo '{"session_id": "test-123", "message": "Test notification"}' | uv run "$PROJECT_DIR/.claude/hooks/notification.py"
if [ $? -eq 0 ]; then
    log_success "Notification hook test passed"
else
    log_error "Notification hook test failed"
fi

# Test 2: Session start hook
log_info "Testing session start hook..."
echo '{"session_id": "test-123", "source": "startup"}' | uv run "$PROJECT_DIR/.claude/hooks/session_start.py"
if [ $? -eq 0 ]; then
    log_success "Session start hook test passed"
else
    log_error "Session start hook test failed"
fi

# Test 3: User prompt submit hook
log_info "Testing user prompt submit hook..."
echo '{"session_id": "test-123", "prompt": "Hello, this is a test prompt"}' | uv run "$PROJECT_DIR/.claude/hooks/user_prompt_submit.py"
if [ $? -eq 0 ]; then
    log_success "User prompt submit hook test passed"
else
    log_error "User prompt submit hook test failed"
fi

# Test 4: Pre-tool use hook (security test)
log_info "Testing pre-tool use security hook..."
echo '{"tool_name": "Bash", "tool_input": {"command": "echo Hello World"}}' | uv run "$PROJECT_DIR/.claude/hooks/pre_tool_use.py"
if [ $? -eq 0 ]; then
    log_success "Pre-tool use hook test passed (safe command)"
else
    log_error "Pre-tool use hook test failed"
fi

# Test 5: Pre-tool use hook (dangerous command test)
log_info "Testing pre-tool use security hook with dangerous command..."
echo '{"tool_name": "Bash", "tool_input": {"command": "rm -rf /"}}' | uv run "$PROJECT_DIR/.claude/hooks/pre_tool_use.py"
if [ $? -eq 2 ]; then
    log_success "Pre-tool use hook correctly blocked dangerous command"
else
    log_error "Pre-tool use hook failed to block dangerous command"
fi

# Test 6: Check log files were created
log_info "Checking if log files were created..."
if [ -f "$PROJECT_DIR/logs/notification.json" ]; then
    log_success "Notification log file created"
else
    log_error "Notification log file not created"
fi

if [ -f "$PROJECT_DIR/logs/user_prompt_submit.json" ]; then
    log_success "User prompt log file created"
else
    log_error "User prompt log file not created"
fi

# Test 7: Check session data
log_info "Checking session data..."
if [ -f "$PROJECT_DIR/.claude/data/sessions/test-123.json" ]; then
    log_success "Session data file created"
    # Show session data content
    echo "Session data content:"
    cat "$PROJECT_DIR/.claude/data/sessions/test-123.json" | jq . 2>/dev/null || cat "$PROJECT_DIR/.claude/data/sessions/test-123.json"
else
    log_error "Session data file not created"
fi

# Test 8: TTS test (if configured)
log_info "Testing TTS functionality..."
if command -v uv >/dev/null 2>&1; then
    # Test pyttsx3 (offline TTS)
    echo "Testing offline TTS..." | uv run "$PROJECT_DIR/.claude/hooks/utils/tts/pyttsx3_tts.py" "Hook test complete" >/dev/null 2>&1 || true
    log_success "TTS test completed (check if you heard audio)"
fi

echo ""
log_success "Claude hooks testing complete!"
echo ""
echo "Log files created in: $PROJECT_DIR/logs/"
echo "Session data in: $PROJECT_DIR/.claude/data/sessions/"
echo ""
echo "You can now use Claude with enhanced hooks functionality!"
