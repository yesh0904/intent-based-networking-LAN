#!/bin/bash

# OSS/BSS Project - Ubuntu Setup Script
# This script installs Docker, Docker Compose, and runs the project

set -e

echo "=========================================="
echo "OSS/BSS Project - Ubuntu Setup"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "Please do not run as root. Run as regular user."
   exit 1
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Step 1: Install Docker if not present
if command_exists docker; then
    echo "✓ Docker already installed"
else
    echo "Installing Docker..."
    sudo apt update
    sudo apt install -y apt-transport-https ca-certificates curl software-properties-common
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
    sudo apt update
    sudo apt install -y docker-ce docker-ce-cli containerd.io
    sudo usermod -aG docker $USER
    echo "✓ Docker installed"
    echo ""
    echo "IMPORTANT: You need to log out and log back in for Docker permissions to take effect."
    echo "After logging back in, run this script again."
    exit 0
fi

# Step 2: Install Docker Compose if not present
if command_exists docker-compose; then
    echo "✓ Docker Compose already installed"
else
    echo "Installing Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    echo "✓ Docker Compose installed"
fi

# Step 3: Start Docker service
echo "Starting Docker service..."
sudo systemctl start docker
sudo systemctl enable docker
echo "✓ Docker service started"
echo ""

# Step 4: Navigate to project directory
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
echo "Project directory: $PROJECT_DIR"

# Check if infra/local exists
if [ ! -d "$PROJECT_DIR/infra/local" ]; then
    echo "ERROR: Directory $PROJECT_DIR/infra/local not found!"
    echo "Make sure you're running this script from the project root directory."
    exit 1
fi

cd "$PROJECT_DIR/infra/local"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
fi

# Step 5: Start all services
echo ""
echo "Starting all services..."
docker-compose up -d

# Step 6: Wait for services to initialize
echo ""
echo "Waiting 60 seconds for services to initialize..."
for i in {60..1}; do
    echo -ne "Time remaining: $i seconds\r"
    sleep 1
done
echo ""

# Step 7: Check container status
echo ""
echo "Checking container status..."
docker-compose ps

# Step 8: Test APIs
echo ""
echo "=========================================="
echo "Testing APIs..."
echo "=========================================="
echo ""

echo "Testing Customer Service..."
curl -s http://localhost:8001/api/customers | python3 -m json.tool || echo "Customer service not ready yet"
echo ""

echo "Testing Catalog Service..."
curl -s http://localhost:8002/api/catalog | python3 -m json.tool || echo "Catalog service not ready yet"
echo ""

echo "Testing Order Service..."
curl -s http://localhost:8003/api/orders | python3 -m json.tool || echo "Order service not ready yet"
echo ""

# Step 9: Display access information
echo ""
echo "=========================================="
echo "✓ Setup Complete!"
echo "=========================================="
echo ""
echo "Access the following URLs in your browser:"
echo "  - Grafana:    http://localhost:3000 (admin/admin)"
echo "  - Prometheus: http://localhost:9090"
echo "  - Frontend:   http://localhost:8080"
echo ""
echo "To run the complete demo:"
echo "  cd $PROJECT_DIR"
echo "  ./FINAL_EXECUTION_GUIDE.sh"
echo ""
echo "To stop all services:"
echo "  cd $PROJECT_DIR/infra/local"
echo "  docker-compose down"
echo ""
echo "=========================================="
