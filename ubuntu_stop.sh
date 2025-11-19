#!/bin/bash

# OSS/BSS Project - Stop Script

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "Stopping OSS/BSS Project"
echo "=========================================="
echo ""

cd "$PROJECT_DIR/infra/local"

echo "Stopping all services..."
docker-compose down

echo ""
echo "✓ All services stopped"
echo ""
echo "To start again, run: ./ubuntu_run.sh"
echo "To remove all data and restart fresh, run: ./ubuntu_clean_restart.sh"
echo ""
