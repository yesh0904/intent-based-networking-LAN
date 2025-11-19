#!/bin/bash

set -e

echo "=========================================="
echo "OSS/BSS Integration Smoke Test"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Test counters
TESTS_PASSED=0
TESTS_FAILED=0

# Helper function
test_step() {
    echo -n "Testing: $1... "
}

test_pass() {
    echo -e "${GREEN}✓ PASS${NC}"
    ((TESTS_PASSED++))
}

test_fail() {
    echo -e "${RED}✗ FAIL${NC}"
    echo "  Error: $1"
    ((TESTS_FAILED++))
}

# Test 1: Health checks
test_step "Service health checks"
all_healthy=true
for port in 8001 8002 8003 8004 8006 8007 8008; do
    if ! curl -s -f "http://localhost:$port/health" > /dev/null 2>&1; then
        all_healthy=false
        break
    fi
done

if [ "$all_healthy" = true ]; then
    test_pass
else
    test_fail "One or more services not healthy"
fi

# Test 2: Database connectivity
test_step "Database connectivity"
if docker exec oss-postgres psql -U ossuser -d ossdb -c "SELECT 1" > /dev/null 2>&1; then
    test_pass
else
    test_fail "Cannot connect to database"
fi

# Test 3: Kafka connectivity
test_step "Kafka connectivity"
if docker exec oss-kafka kafka-broker-api-versions --bootstrap-server localhost:9092 > /dev/null 2>&1; then
    test_pass
else
    test_fail "Cannot connect to Kafka"
fi

# Test 4: List customers
test_step "Fetch customer list"
customers=$(curl -s http://localhost:8001/api/customers)
if echo "$customers" | grep -q "Acme Corporation"; then
    test_pass
else
    test_fail "Cannot fetch customers"
fi

# Test 5: List service catalog
test_step "Fetch service catalog"
catalog=$(curl -s http://localhost:8002/api/catalog)
if echo "$catalog" | grep -q "5G Network Slice"; then
    test_pass
else
    test_fail "Cannot fetch catalog"
fi

# Test 6: Create order
test_step "Create service order"
order_response=$(curl -s -X POST http://localhost:8003/api/orders \
    -H "Content-Type: application/json" \
    -d '{"customer_id": 1, "service_id": 1}')

order_id=$(echo "$order_response" | grep -o '"order_id":[0-9]*' | grep -o '[0-9]*')

if [ -n "$order_id" ] && [ "$order_id" -gt 0 ]; then
    test_pass
    echo "  Order ID: $order_id"
else
    test_fail "Failed to create order"
    order_id=1  # Use fallback for remaining tests
fi

# Test 7: Verify order in database
test_step "Verify order in database"
db_check=$(docker exec oss-postgres psql -U ossuser -d ossdb -t -c \
    "SELECT COUNT(*) FROM service_orders WHERE id = $order_id" 2>/dev/null | tr -d ' ')

if [ "$db_check" = "1" ]; then
    test_pass
else
    test_fail "Order not found in database"
fi

# Test 8: Wait for orchestration
test_step "Wait for ONAP orchestration (10s)"
sleep 10
test_pass

# Test 9: Check order status
test_step "Verify order status updated"
order_status=$(curl -s "http://localhost:8003/api/orders/$order_id")

if echo "$order_status" | grep -q "orchestrating\|completed"; then
    test_pass
else
    test_fail "Order status not updated"
fi

# Test 10: Check ONAP orchestrations
test_step "Verify ONAP orchestration"
onap_response=$(curl -s http://localhost:8006/api/orchestrate/services)

if echo "$onap_response" | grep -q "request_id"; then
    test_pass
else
    test_fail "No ONAP orchestrations found"
fi

# Test 11: Check Kafka topics
test_step "Verify Kafka topics exist"
topics=$(docker exec oss-kafka kafka-topics --list --bootstrap-server localhost:9092 2>/dev/null)

if echo "$topics" | grep -q "order.created" && echo "$topics" | grep -q "monitoring.alarms"; then
    test_pass
else
    test_fail "Required Kafka topics not found"
fi

# Test 12: Check alarms
test_step "Verify alarm processing"
sleep 5  # Wait for alarms to be generated
alarms=$(curl -s "http://localhost:8007/api/alarms?limit=1")

if echo "$alarms" | grep -q "severity"; then
    test_pass
else
    test_fail "No alarms found"
fi

# Test 13: Check Prometheus metrics
test_step "Verify Prometheus metrics"
metrics=$(curl -s http://localhost:8003/metrics)

if echo "$metrics" | grep -q "order_service_orders_total"; then
    test_pass
else
    test_fail "Prometheus metrics not available"
fi

# Test 14: Check Grafana
test_step "Verify Grafana accessibility"
if curl -s -f http://localhost:3000/api/health > /dev/null 2>&1; then
    test_pass
else
    test_fail "Grafana not accessible"
fi

# Test 15: Check frontend
test_step "Verify frontend accessibility"
if curl -s -f http://localhost:8080 > /dev/null 2>&1; then
    test_pass
else
    test_fail "Frontend not accessible"
fi

# Summary
echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo ""
echo -e "Tests Passed: ${GREEN}$TESTS_PASSED${NC}"
echo -e "Tests Failed: ${RED}$TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}All tests passed! ✓${NC}"
    echo ""
    exit 0
else
    echo -e "${RED}Some tests failed. Please check the logs.${NC}"
    echo ""
    echo "Troubleshooting tips:"
    echo "  1. Ensure all services are running: docker-compose ps"
    echo "  2. Check service logs: docker-compose logs <service-name>"
    echo "  3. Wait longer for services to initialize (60+ seconds)"
    echo "  4. Restart services: docker-compose restart"
    echo ""
    exit 1
fi
