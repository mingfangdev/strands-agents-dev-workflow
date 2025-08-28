# AWS SSO Configuration Guide

This guide explains how to set up AWS SSO authentication for the coding-agents project using standard AWS CLI commands.

## Prerequisites

1. **AWS CLI v2** installed and configured
2. **AWS SSO** enabled in your AWS account
3. **Access** to the `wealth-dev-au` SSO profile

## Setup Steps

### 1. Configure AWS SSO Profile

```bash
# Configure the wealth-dev-au SSO profile
aws configure sso

# You'll be prompted for:
# - SSO start URL: [Your SSO portal URL]
# - SSO Region: [Your SSO region, e.g., ap-southeast-2]
# - Profile name: wealth-dev-au
# - SSO account ID: [Your AWS account ID]
# - SSO role name: [Your SSO role name]
# - Default region: ap-southeast-2
# - Default output format: json
```

### 2. Test the Configuration

```bash
# List configured profiles
aws configure list-profiles

# Test authentication
aws sso login --profile wealth-dev-au

# Verify credentials
aws sts get-caller-identity --profile wealth-dev-au
```

### 3. Set Default Profile (Optional)

```bash
# Set as default profile
export AWS_PROFILE=wealth-dev-au

# Or add to your shell profile (~/.zshrc, ~/.bashrc)
echo 'export AWS_PROFILE=wealth-dev-au' >> ~/.zshrc
source ~/.zshrc
```

## Usage

### Manual Authentication

```bash
# Login to AWS SSO
aws sso login --profile wealth-dev-au

# Export credentials to environment variables
export $(aws configure export-credentials --profile wealth-dev-au --format env)
```

### Using Make Commands

The project's Makefile automatically handles AWS SSO authentication:

```bash
# Run the agent (automatically authenticates)
make run

# Run a single command (automatically authenticates)
make run-cmd "List all Python files in src directory"

# Health check (automatically authenticates)
make health
```

## Troubleshooting

### Common Issues

1. **Profile not found**
   ```bash
   # Check available profiles
   aws configure list-profiles
   
   # Reconfigure if needed
   aws configure sso
   ```

2. **Session expired**
   ```bash
   # Re-authenticate
   aws sso login --profile wealth-dev-au
   ```

3. **Permission denied**
   - Verify your SSO role has the required permissions
   - Check with your AWS administrator

### Environment Variables

If you prefer to use environment variables instead of SSO:

```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=ap-southeast-2
```

## Security Notes

- AWS SSO tokens expire automatically (typically 8-12 hours)
- Credentials are stored securely in `~/.aws/sso/cache/`
- No long-term access keys are stored on your machine
- Always use `aws sso logout` when switching between accounts

## Migration from Custom Command

If you were previously using the custom `authenticate --to=wealth-dev-au` command:

1. **Remove** any custom authentication scripts
2. **Follow** the SSO setup steps above
3. **Update** your shell profile if needed
4. **Test** with `make run` or `make health`

The project now uses standard AWS CLI commands and will automatically handle authentication through the Makefile.
