#!/bin/bash

# OSS/BSS Project - Quick Run Script (for already installed systems)
# Use this if Docker is already installed

set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "Starting OSS/BSS Project"
echo "=========================================="
echo ""

# Check if infra/local exists
if [ ! -d "$PROJECT_DIR/infra/local" ]; then
    echo "ERROR: Directory $PROJECT_DIR/infra/local not found!"
    echo "Current directory: $(pwd)"
    echo "Make sure you're running this script from the project root directory."
    exit 1
fi

cd "$PROJECT_DIR/infra/local"

echo "Starting all services..."
docker-compose up -d

echo ""
echo "Waiting 60 seconds for services to initialize..."
for i in {60..1}; do
    echo -ne "Time remaining: $i seconds\r"
    sleep 1
done
echo ""

echo ""
echo "Checking container status..."
docker-compose ps

echo ""
echo "=========================================="
echo "✓ All services started!"
echo "=========================================="
echo ""
echo "Access URLs:"
echo "  - Grafana:    http://localhost:3000 (admin/admin)"
echo "  - Prometheus: http://localhost:9090"
echo "  - Frontend:   http://localhost:8080"
echo ""
echo "Run complete demo:"
echo "  cd $PROJECT_DIR && ./FINAL_EXECUTION_GUIDE.sh"
echo ""
