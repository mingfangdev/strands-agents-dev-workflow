#!/bin/bash

# AWS SSO Setup Script for coding-agents project
# This script helps configure AWS SSO for the wealth-dev-au profile

set -e

echo "🔐 AWS SSO Setup for coding-agents project"
echo "=========================================="

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI is not installed"
    echo "Please install AWS CLI v2 first:"
    echo "  macOS: brew install awscli"
    echo "  Linux: curl 'https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip' -o 'awscliv2.zip'"
    echo "  Windows: Download from https://aws.amazon.com/cli/"
    exit 1
fi

echo "✅ AWS CLI found: $(aws --version)"

# Check if profile already exists
if aws configure list-profiles | grep -q "wealth-dev-au"; then
    echo "✅ AWS SSO profile 'wealth-dev-au' already exists"
    echo ""
    echo "To authenticate, run:"
    echo "  aws sso login --profile wealth-dev-au"
    echo ""
    echo "To test, run:"
    echo "  aws sts get-caller-identity --profile wealth-dev-au"
    exit 0
fi

echo "📝 Setting up AWS SSO profile 'wealth-dev-au'..."
echo ""

# Interactive configuration
echo "Please provide the following information:"
echo ""

# Get SSO start URL
read -p "SSO start URL (e.g., https://your-portal.awsapps.com/start): " sso_start_url
if [ -z "$sso_start_url" ]; then
    echo "❌ SSO start URL is required"
    exit 1
fi

# Get SSO region
read -p "SSO region (e.g., ap-southeast-2): " sso_region
if [ -z "$sso_region" ]; then
    echo "❌ SSO region is required"
    exit 1
fi

# Get account ID
read -p "AWS account ID: " account_id
if [ -z "$account_id" ]; then
    echo "❌ AWS account ID is required"
    exit 1
fi

# Get role name
read -p "SSO role name: " role_name
if [ -z "$role_name" ]; then
    echo "❌ SSO role name is required"
    exit 1
fi

# Get default region
read -p "Default region (default: ap-southeast-2): " default_region
default_region=${default_region:-ap-southeast-2}

# Get output format
read -p "Output format (default: json): " output_format
output_format=${output_format:-json}

echo ""
echo "📋 Configuration summary:"
echo "  SSO start URL: $sso_start_url"
echo "  SSO region: $sso_region"
echo "  Profile name: wealth-dev-au"
echo "  Account ID: $account_id"
echo "  Role name: $role_name"
echo "  Default region: $default_region"
echo "  Output format: $output_format"
echo ""

read -p "Proceed with this configuration? (y/N): " confirm
if [[ ! $confirm =~ ^[Yy]$ ]]; then
    echo "❌ Setup cancelled"
    exit 1
fi

# Create the profile using AWS CLI
echo "🔧 Creating AWS SSO profile..."
aws configure set sso_start_url "$sso_start_url" --profile wealth-dev-au
aws configure set sso_region "$sso_region" --profile wealth-dev-au
aws configure set sso_account_id "$account_id" --profile wealth-dev-au
aws configure set sso_role_name "$role_name" --profile wealth-dev-au
aws configure set region "$default_region" --profile wealth-dev-au
aws configure set output "$output_format" --profile wealth-dev-au

echo "✅ AWS SSO profile 'wealth-dev-au' created successfully!"
echo ""

# Test the configuration
echo "🧪 Testing the configuration..."
if aws sso login --profile wealth-dev-au; then
    echo "✅ Authentication successful!"
    echo ""
    echo "🔍 Testing AWS API access..."
    if aws sts get-caller-identity --profile wealth-dev-au; then
        echo "✅ AWS API access confirmed!"
        echo ""
        echo "🎉 Setup complete! You can now use:"
        echo "  make run          # Run the agent"
        echo "  make health       # Health check"
        echo "  make run-cmd      # Run single command"
        echo ""
        echo "💡 Remember to re-authenticate when your session expires:"
        echo "  aws sso login --profile wealth-dev-au"
    else
        echo "❌ AWS API access failed"
        echo "Please check your permissions and try again"
        exit 1
    fi
else
    echo "❌ Authentication failed"
    echo "Please check your SSO configuration and try again"
    exit 1
fi
