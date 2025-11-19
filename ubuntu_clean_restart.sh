#!/bin/bash

# OSS/BSS Project - Clean Restart Script
# Removes all data and starts fresh

set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "Clean Restart - OSS/BSS Project"
echo "=========================================="
echo ""
echo "WARNING: This will remove all data!"
echo ""
read -p "Continue? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cancelled."
    exit 0
fi

cd "$PROJECT_DIR/infra/local"

echo "Stopping and removing all containers and volumes..."
docker-compose down -v

echo ""
echo "Starting fresh..."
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
echo "✓ Clean restart complete!"
echo "=========================================="
echo ""
