# Testing Scripts

This directory contains scripts for testing various components of the Code Assistant.

## OAuth Testing Scripts

### `run_git_oauth.py`
Tests GitHub OAuth authentication flow.

**Usage:**
```bash
# Test redirect flow (default)
python scripts/testing/run_git_oauth.py --mode redirect --port 8080

# Test device flow
python scripts/testing/run_git_oauth.py --mode device

# Custom scopes
python scripts/testing/run_git_oauth.py --scopes "repo read:user user:email admin:org"
```

**Required Environment Variables:**
- `GITHUB_CLIENT_ID`: GitHub OAuth app client ID
- `GITHUB_CLIENT_SECRET`: GitHub OAuth app client secret

### `run_jira_oauth.py`
Tests Jira/Atlassian OAuth authentication flow.

**Usage:**
```bash
# Basic Jira OAuth test
python scripts/testing/run_jira_oauth.py --port 8080

# Custom scopes
python scripts/testing/run_jira_oauth.py --scopes "read:jira-user read:jira-work write:jira-work offline_access"
```

**Required Environment Variables:**
- `ATLASSIAN_CLIENT_ID`: Atlassian OAuth app client ID
- `ATLASSIAN_CLIENT_SECRET`: Atlassian OAuth app client secret

## Main Testing Script

### `../test_hooks.sh`
Tests Claude hooks functionality including notification, session management, and security features.

**Usage:**
```bash
# Run all hook tests
bash scripts/test_hooks.sh
```

Tests include:
- Notification hooks
- Session management
- User prompt processing
- Security validation for dangerous commands
- Text-to-speech (TTS) functionality
- Log file creation

## Test Data Cleanup

After running tests, you may want to clean up test data:

```bash
# Remove test session data
rm -f .claude/data/sessions/test-*.json

# Clean test logs
rm -f logs/test_*.json

# Remove OAuth test artifacts
rm -f .oauth_tokens/test_*.json
```

## Notes

- All scripts support `--help` flag for detailed usage information
- OAuth scripts will open a browser window for authentication
- Ensure proper environment variables are set before running OAuth tests
- Test scripts create minimal output and should not interfere with production data