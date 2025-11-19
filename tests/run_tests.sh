#!/bin/bash

echo "=========================================="
echo "Running All Tests"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

TOTAL_PASSED=0
TOTAL_FAILED=0

# Unit Tests
echo "Running Unit Tests..."
echo "--------------------"

if [ -f "../services/order/test_order.py" ]; then
    cd ../services/order
    if python -m pytest test_order.py -v; then
        echo -e "${GREEN}✓ Order service unit tests passed${NC}"
        ((TOTAL_PASSED++))
    else
        echo -e "${RED}✗ Order service unit tests failed${NC}"
        ((TOTAL_FAILED++))
    fi
    cd ../../tests
else
    echo "Unit test file not found"
    ((TOTAL_FAILED++))
fi

echo ""

# Integration Tests
echo "Running Integration Tests..."
echo "----------------------------"

if [ -f "./integration_smoke_test.sh" ]; then
    chmod +x ./integration_smoke_test.sh
    if ./integration_smoke_test.sh; then
        echo -e "${GREEN}✓ Integration tests passed${NC}"
        ((TOTAL_PASSED++))
    else
        echo -e "${RED}✗ Integration tests failed${NC}"
        ((TOTAL_FAILED++))
    fi
else
    echo "Integration test file not found"
    ((TOTAL_FAILED++))
fi

echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo -e "Test Suites Passed: ${GREEN}$TOTAL_PASSED${NC}"
echo -e "Test Suites Failed: ${RED}$TOTAL_FAILED${NC}"
echo ""

if [ $TOTAL_FAILED -eq 0 ]; then
    echo -e "${GREEN}All test suites passed! ✓${NC}"
    exit 0
else
    echo -e "${RED}Some test suites failed.${NC}"
    exit 1
fi
