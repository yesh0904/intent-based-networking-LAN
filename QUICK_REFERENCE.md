# OSS/BSS Prototype - Quick Reference Guide

## 🚀 Quick Start

```bash
cd infra/local
docker-compose up -d
# Wait 60 seconds
# Open http://localhost:8080
```

## 📍 Important URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| Frontend Dashboard | http://localhost:8080 | - |
| Grafana | http://localhost:3000 | admin/admin |
| Prometheus | http://localhost:9090 | - |
| Order API | http://localhost:8003/api/orders | - |
| Customer API | http://localhost:8001/api/customers | - |
| Catalog API | http://localhost:8002/api/catalog | - |
| ONAP API | http://localhost:8006/api/orchestrate/services | - |
| Alarms API | http://localhost:8007/api/alarms | - |

## 🔧 Common Commands

### Start Services
```bash
cd infra/local
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f <service-name>
# Example: docker-compose logs -f order-service
```

### Restart Service
```bash
docker-compose restart <service-name>
```

### Check Service Health
```bash
curl http://localhost:8003/health
```

### Create Test Order
```bash
curl -X POST http://localhost:8003/api/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "service_id": 1}'
```

### View Orders
```bash
curl http://localhost:8003/api/orders | jq .
```

### View Alarms
```bash
curl http://localhost:8007/api/alarms?limit=10 | jq .
```

### Run Tests
```bash
cd tests
./integration_smoke_test.sh
```

## 🐳 Docker Commands

### List Running Containers
```bash
docker-compose ps
```

### View Container Logs
```bash
docker logs oss-order-service -f
```

### Execute Command in Container
```bash
docker exec -it oss-postgres psql -U ossuser -d ossdb
```

### Rebuild Service
```bash
docker-compose up -d --build order-service
```

## 📊 Database Queries

### Connect to Database
```bash
docker exec -it oss-postgres psql -U ossuser -d ossdb
```

### View Orders
```sql
SELECT * FROM service_orders ORDER BY created_at DESC LIMIT 10;
```

### View Customers
```sql
SELECT * FROM customers;
```

### View Service Catalog
```sql
SELECT * FROM service_catalog;
```

### View Alarms
```sql
SELECT * FROM alarms ORDER BY created_at DESC LIMIT 10;
```

## 📨 Kafka Commands

### List Topics
```bash
docker exec -it oss-kafka kafka-topics --list --bootstrap-server localhost:9092
```

### Consume Messages
```bash
docker exec -it oss-kafka kafka-console-consumer \
  --bootstrap-server localhost:9092 \
  --topic monitoring.alarms \
  --from-beginning \
  --max-messages 5
```

### Produce Test Message
```bash
docker exec -it oss-kafka kafka-console-producer \
  --bootstrap-server localhost:9092 \
  --topic test-topic
```

## 📈 Prometheus Queries

Open http://localhost:9090 and try these queries:

- `order_service_orders_total` - Total orders
- `alarm_manager_active_alarms` - Active alarms
- `onap_orchestrations_total` - ONAP orchestrations
- `assurance_sla_violations_total` - SLA violations

## 🔍 Troubleshooting

### Services Not Starting
```bash
# Check Docker resources
docker system df

# Increase memory in Docker Desktop settings
# Restart Docker
```

### Port Conflicts
```bash
# Find process using port
lsof -ti:8080 | xargs kill -9

# Or change port in docker-compose.yml
```

### Kafka Connection Issues
```bash
# Wait 30-60 seconds for Kafka to initialize
# Check Kafka logs
docker-compose logs kafka

# Restart Kafka
docker-compose restart kafka zookeeper
```

### Database Connection Issues
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# View logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

### Service Crashes
```bash
# View logs
docker-compose logs <service-name>

# Restart service
docker-compose restart <service-name>

# Rebuild if code changed
docker-compose up -d --build <service-name>
```

## 📝 API Examples

### Get JWT Token
```bash
curl -X POST http://localhost:8001/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1}'
```

### Create Order with Auth
```bash
TOKEN="your-jwt-token"
curl -X POST http://localhost:8003/api/orders \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"customer_id": 1, "service_id": 1}'
```

### Get Order Status
```bash
curl http://localhost:8003/api/orders/1 | jq .
```

### List Service Catalog
```bash
curl http://localhost:8002/api/catalog | jq .
```

### Check ONAP Orchestrations
```bash
curl http://localhost:8006/api/orchestrate/services | jq .
```

### Acknowledge Alarm
```bash
curl -X POST http://localhost:8007/api/alarms/1/acknowledge
```

## 🎯 Demo Workflow

1. **Start System**
   ```bash
   cd infra/local && docker-compose up -d
   ```

2. **Wait for Initialization**
   ```bash
   sleep 60
   ```

3. **Open Dashboard**
   - Browser: http://localhost:8080

4. **Create Order**
   - Select customer and service
   - Click "Create Order"

5. **Monitor Progress**
   - Watch status change: pending → orchestrating → completed
   - Check Grafana: http://localhost:3000

6. **Verify Backend**
   ```bash
   curl http://localhost:8003/api/orders/1
   curl http://localhost:8006/api/orchestrate/services
   curl http://localhost:8007/api/alarms?limit=5
   ```

7. **Run Tests**
   ```bash
   cd tests && ./integration_smoke_test.sh
   ```

## 📚 Documentation Links

- [Main README](README.md)
- [Architecture](docs/architecture.md)
- [Local Setup](docs/setup_local.md)
- [AWS Setup](docs/setup_aws.md)
- [API Spec](docs/api_spec.yaml)
- [Grading Checklist](docs/grading_checklist.md)
- [Demo Script](demo/demo_script.txt)

## 🆘 Getting Help

1. Check service logs: `docker-compose logs <service>`
2. Review troubleshooting section in docs
3. Verify all prerequisites are installed
4. Ensure sufficient system resources (8GB RAM minimum)
5. Check GitHub issues or documentation

## 💡 Tips

- Always wait 60 seconds after starting services
- Use `jq` for pretty JSON output
- Check health endpoints before running tests
- Monitor Grafana for real-time metrics
- Use `docker-compose restart` for quick fixes
- Keep terminal windows open for logs

## 🎓 For Graders

**Quick Verification (5 minutes)**:
```bash
# 1. Start
cd infra/local && docker-compose up -d && sleep 60

# 2. Test
curl -X POST http://localhost:8003/api/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "service_id": 1}'

# 3. Verify
sleep 10
curl http://localhost:8003/api/orders/1 | jq .

# 4. Run tests
cd ../../tests && ./integration_smoke_test.sh
```

**Expected Result**: All tests pass, order status is "completed"

---

**Last Updated**: November 2025  
**Version**: 1.0.0
