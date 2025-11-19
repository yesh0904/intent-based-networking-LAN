# Grading Checklist - OSS/BSS Prototype

## Total Points: 100

---

## 1. Functional Demo (40 points)

### 1.1 Service Ordering (10 points)
- [ ] **5 pts**: Customer can select service from catalog via dashboard
- [ ] **3 pts**: Order is created and stored in database
- [ ] **2 pts**: Order ID and status are returned to user

**Evidence Required**:
- Screenshot of dashboard showing order creation
- API response showing order ID
- Database query: `SELECT * FROM service_orders WHERE id = <order_id>;`

**Verification Command**:
```bash
curl -X POST http://localhost:8003/api/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "service_id": 1}'
```

### 1.2 ONAP Orchestration (10 points)
- [ ] **4 pts**: Order service triggers ONAP orchestration
- [ ] **3 pts**: ONAP mock simulates deployment (5-10 seconds)
- [ ] **3 pts**: Orchestration status is tracked and updated

**Evidence Required**:
- ONAP service logs showing orchestration request
- Order status changes from "pending" → "orchestrating" → "completed"

**Verification Command**:
```bash
# Check ONAP orchestrations
curl http://localhost:8006/api/orchestrate/services

# Check order status
curl http://localhost:8003/api/orders/1
```

### 1.3 Monitoring & Alarms (8 points)
- [ ] **3 pts**: Monitoring simulator generates alarms
- [ ] **3 pts**: Alarms are published to Kafka topic
- [ ] **2 pts**: Alarms are stored in database

**Evidence Required**:
- Kafka console showing alarm messages
- Database query: `SELECT * FROM alarms LIMIT 10;`
- Monitoring simulator logs

**Verification Command**:
```bash
# Check alarms via API
curl http://localhost:8007/api/alarms?limit=10

# Check Kafka topic
docker exec -it oss-kafka kafka-console-consumer \
  --bootstrap-server localhost:9092 \
  --topic monitoring.alarms \
  --from-beginning \
  --max-messages 5
```

### 1.4 Alarm Processing (6 points)
- [ ] **3 pts**: Alarm manager consumes alarms from Kafka
- [ ] **2 pts**: Alarms are correlated and processed
- [ ] **1 pt**: Correlated alarms published to new topic

**Evidence Required**:
- Alarm manager logs showing consumption
- Kafka topic `alarms.correlated` has messages

**Verification Command**:
```bash
docker-compose logs alarm-manager | grep "Alarm.*stored"
```

### 1.5 SLA Assurance (6 points)
- [ ] **3 pts**: Assurance service evaluates SLA compliance
- [ ] **2 pts**: SLA violations are detected for critical alarms
- [ ] **1 pt**: Service status updates published

**Evidence Required**:
- Assurance service logs
- Prometheus metrics showing SLA violations
- Kafka topic `service.status` has messages

**Verification Command**:
```bash
# Check SLA metrics
curl http://localhost:8008/metrics | grep sla_violations

# Check assurance logs
docker-compose logs assurance-service
```

---

## 2. Code Quality & Tests (20 points)

### 2.1 Code Organization (5 points)
- [ ] **2 pts**: Clear directory structure
- [ ] **2 pts**: Consistent naming conventions
- [ ] **1 pt**: README files in each service directory

**Evidence Required**: Repository structure matches specification

### 2.2 Code Quality (5 points)
- [ ] **2 pts**: Proper error handling in services
- [ ] **2 pts**: Logging implemented consistently
- [ ] **1 pt**: Environment variable configuration

**Evidence Required**: Code review of 2-3 services

### 2.3 Unit Tests (5 points)
- [ ] **3 pts**: Unit tests exist for order service
- [ ] **2 pts**: Tests can be run successfully

**Evidence Required**:
```bash
cd services/order
python -m pytest test_order.py -v
```

### 2.4 Integration Tests (5 points)
- [ ] **3 pts**: Integration smoke test covers end-to-end flow
- [ ] **2 pts**: Test passes successfully

**Evidence Required**:
```bash
./tests/integration_smoke_test.sh
```

---

## 3. Architecture & Documentation (15 points)

### 3.1 Architecture Diagrams (5 points)
- [ ] **2 pts**: High-level architecture diagram
- [ ] **2 pts**: Sequence diagram for order flow
- [ ] **1 pt**: Component descriptions

**Evidence Required**: `docs/architecture.md` contains diagrams

### 3.2 Setup Documentation (5 points)
- [ ] **3 pts**: Local setup guide is complete and accurate
- [ ] **2 pts**: Troubleshooting section included

**Evidence Required**: `docs/setup_local.md` can be followed successfully

### 3.3 API Documentation (5 points)
- [ ] **3 pts**: OpenAPI specification complete
- [ ] **2 pts**: Example curl commands provided

**Evidence Required**: `docs/api_spec.yaml` is valid OpenAPI 3.0

---

## 4. Presentation (15 points)

### 4.1 Slide Deck (8 points)
- [ ] **2 pts**: Title slide with project overview
- [ ] **2 pts**: Architecture slides (2-3 slides)
- [ ] **2 pts**: Demo walkthrough slides
- [ ] **2 pts**: Results and conclusions

**Evidence Required**: `demo/slides.pptx` has 10 slides with speaker notes

### 4.2 Demo Script (4 points)
- [ ] **2 pts**: Step-by-step demo commands
- [ ] **2 pts**: Expected outputs documented

**Evidence Required**: `demo/demo_script.txt` is complete

### 4.3 Presentation Delivery (3 points)
- [ ] **2 pts**: Demo completes in 5-10 minutes
- [ ] **1 pt**: Student can explain architecture

**Evidence Required**: Live demo or recorded video

---

## 5. Extra Credit (10 points)

### 5.1 AWS Deployment (5 points)
- [ ] **3 pts**: Terraform/CDK templates provided
- [ ] **2 pts**: Deployment instructions documented

**Evidence Required**: `infra/aws/` directory with working templates

### 5.2 ML SLA Prediction (3 points)
- [ ] **2 pts**: Simple ML model implemented
- [ ] **1 pt**: Sample dataset and notebook provided

**Evidence Required**: `ml/sla_prediction.ipynb` exists and runs

### 5.3 CI/CD Pipeline (2 points)
- [ ] **2 pts**: GitHub Actions or similar CI/CD configured

**Evidence Required**: `.github/workflows/` directory with pipeline

---

## Grading Summary

| Category | Points | Score |
|----------|--------|-------|
| Functional Demo | 40 | |
| Code Quality & Tests | 20 | |
| Architecture & Documentation | 15 | |
| Presentation | 15 | |
| Extra Credit | 10 | |
| **Total** | **100** | |

---

## Quick Verification Checklist

Run these commands to verify all components:

```bash
# 1. Check all services are running
cd infra/local
docker-compose ps

# 2. Health check all services
for port in 8001 8002 8003 8004 8006 8007 8008; do
  echo "Checking port $port..."
  curl -s http://localhost:$port/health | jq .
done

# 3. Create test order
curl -X POST http://localhost:8003/api/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "service_id": 1}' | jq .

# 4. Check order status (wait 10 seconds)
sleep 10
curl http://localhost:8003/api/orders/1 | jq .

# 5. Check alarms
curl http://localhost:8007/api/alarms?limit=5 | jq .

# 6. Check metrics
curl http://localhost:8003/metrics | grep order_service_orders_total

# 7. Run integration test
cd ../../tests
./integration_smoke_test.sh

# 8. Access dashboards
echo "Frontend: http://localhost:8080"
echo "Grafana: http://localhost:3000 (admin/admin)"
echo "Prometheus: http://localhost:9090"
```

---

## Common Issues & Solutions

### Issue: Services not starting
**Solution**: Check Docker resources, increase memory to 8GB minimum

### Issue: Kafka connection errors
**Solution**: Wait 30-60 seconds for Kafka to fully initialize

### Issue: Database connection errors
**Solution**: Check PostgreSQL logs, ensure init script ran successfully

### Issue: Port conflicts
**Solution**: Stop conflicting services or modify ports in docker-compose.yml

---

## Submission Checklist

- [ ] Complete source code repository
- [ ] All services start successfully
- [ ] Integration test passes
- [ ] Documentation complete
- [ ] Slide deck prepared
- [ ] Demo video recorded (optional)
- [ ] README.md updated with student name

---

**Grader Notes**: This checklist maps directly to the rubric. Each item should have clear evidence (logs, screenshots, or command output). The student should be able to demonstrate all features in a 20-minute session.
