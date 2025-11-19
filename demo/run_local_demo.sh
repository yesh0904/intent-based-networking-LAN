#!/bin/bash

set -e

echo "=========================================="
echo "OSS/BSS Prototype - Local Demo Launcher"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker and Docker Compose found${NC}"
echo ""

# Navigate to infra directory
cd "$(dirname "$0")/../infra/local"

# Start services
echo "Starting all services..."
docker-compose up -d

echo ""
echo "Waiting for services to initialize (60 seconds)..."
sleep 60

# Health check
echo ""
echo "Performing health checks..."

services=(
    "8001:Customer Service"
    "8002:Catalog Service"
    "8003:Order Service"
    "8004:Billing Service"
    "8006:ONAP Integration"
    "8007:Alarm Manager"
    "8008:Assurance Service"
)

all_healthy=true
for service in "${services[@]}"; do
    port="${service%%:*}"
    name="${service##*:}"
    
    if curl -s -f "http://localhost:$port/health" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} $name (port $port)"
    else
        echo -e "${RED}✗${NC} $name (port $port) - NOT RESPONDING"
        all_healthy=false
    fi
done

if [ "$all_healthy" = false ]; then
    echo ""
    echo -e "${YELLOW}Warning: Some services are not healthy. Waiting additional 30 seconds...${NC}"
    sleep 30
fi

# Create sample order
echo ""
echo "Creating sample service order..."

order_response=$(curl -s -X POST http://localhost:8003/api/orders \
    -H "Content-Type: application/json" \
    -d '{"customer_id": 1, "service_id": 1}')

order_id=$(echo $order_response | grep -o '"order_id":[0-9]*' | grep -o '[0-9]*')

if [ -n "$order_id" ]; then
    echo -e "${GREEN}✓ Order created successfully (ID: $order_id)${NC}"
else
    echo -e "${RED}✗ Failed to create order${NC}"
    echo "Response: $order_response"
fi

# Wait for orchestration
echo ""
echo "Waiting for ONAP orchestration (10 seconds)..."
sleep 10

# Check order status
echo ""
echo "Checking order status..."
curl -s "http://localhost:8003/api/orders/$order_id" | python3 -m json.tool || echo "Failed to fetch order"

# Show alarms
echo ""
echo "Fetching recent alarms..."
curl -s "http://localhost:8007/api/alarms?limit=3" | python3 -m json.tool || echo "No alarms yet"

# Run integration test
echo ""
echo "Running integration smoke test..."
cd ../../tests
if [ -f "./integration_smoke_test.sh" ]; then
    chmod +x ./integration_smoke_test.sh
    ./integration_smoke_test.sh
else
    echo -e "${YELLOW}Integration test script not found${NC}"
fi

# Summary
echo ""
echo "=========================================="
echo "Demo Setup Complete!"
echo "=========================================="
echo ""
echo "Access the following URLs:"
echo ""
echo -e "  ${GREEN}Frontend Dashboard:${NC}  http://localhost:8080"
echo -e "  ${GREEN}Grafana:${NC}             http://localhost:3000 (admin/admin)"
echo -e "  ${GREEN}Prometheus:${NC}          http://localhost:9090"
echo ""
echo "API Endpoints:"
echo ""
echo "  Order Service:    http://localhost:8003/api/orders"
echo "  Customer Service: http://localhost:8001/api/customers"
echo "  Catalog Service:  http://localhost:8002/api/catalog"
echo "  ONAP Integration: http://localhost:8006/api/orchestrate/services"
echo "  Alarm Manager:    http://localhost:8007/api/alarms"
echo ""
echo "To view logs:"
echo "  cd infra/local && docker-compose logs -f <service-name>"
echo ""
echo "To stop all services:"
echo "  cd infra/local && docker-compose down"
echo ""
echo -e "${GREEN}Happy demoing!${NC}"
echo ""
