#!/bin/bash

# OSS/BSS Project - Directory Check Script
# Run this to diagnose directory issues

echo "=========================================="
echo "OSS/BSS Project - Directory Check"
echo "=========================================="
echo ""

echo "Current directory:"
pwd
echo ""

echo "Script location:"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
echo "$SCRIPT_DIR"
echo ""

echo "Checking for required directories..."
echo ""

if [ -d "infra" ]; then
    echo "✓ infra/ directory found"
else
    echo "✗ infra/ directory NOT found"
fi

if [ -d "infra/local" ]; then
    echo "✓ infra/local/ directory found"
else
    echo "✗ infra/local/ directory NOT found"
fi

if [ -f "infra/local/docker-compose.yml" ]; then
    echo "✓ docker-compose.yml found"
else
    echo "✗ docker-compose.yml NOT found"
fi

if [ -d "services" ]; then
    echo "✓ services/ directory found"
else
    echo "✗ services/ directory NOT found"
fi

echo ""
echo "Listing current directory contents:"
ls -la
echo ""

echo "Listing infra/ contents (if exists):"
if [ -d "infra" ]; then
    ls -la infra/
else
    echo "infra/ directory does not exist"
fi
echo ""

echo "Listing infra/local/ contents (if exists):"
if [ -d "infra/local" ]; then
    ls -la infra/local/
else
    echo "infra/local/ directory does not exist"
fi
echo ""

echo "=========================================="
echo "Diagnosis complete!"
echo "=========================================="
echo ""
echo "If directories are missing, you may need to:"
echo "1. Clone the repository again"
echo "2. Make sure you're in the correct directory"
echo "3. Check if files were extracted properly"
echo ""
