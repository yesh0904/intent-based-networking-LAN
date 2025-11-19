# Local Setup Guide

## Prerequisites

- Docker Desktop or Docker Engine (20.10+)
- Docker Compose (2.0+)
- 8-16 GB RAM available
- 10 GB disk space
- Git

## Quick Start (20 Minute Demo)

### Step 1: Clone Repository
```bash
git clone <repository-url>
cd project-root
```

### Step 2: Start All Services
```bash
cd infra/local
docker-compose up -d
```

This will start:
- PostgreSQL database
- Kafka + Zookeeper
- All microservices (8 services)
- Prometheus + Grafana
- Frontend dashboard
- Monitoring simulator

### Step 3: Wait for Services to Initialize
```bash
# Check service health (wait until all are healthy)
docker-compose ps
```

Services typically take 30-60 seconds to be fully ready.

### Step 4: Access Dashboards

- **Frontend Dashboard**: http://localhost:8080
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090

### Step 5: Create Test Order

**Option A: Via Dashboard**
1. Open http://localhost:8080
2. Select "Acme Corporation" as customer
3. Select "5G Network Slice" as service
4. Click "Create Order"
5. Watch order status update in real-time

**Option B: Via API**
```bash
curl -X POST http://localhost:8003/api/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "service_id": 1}'
```

### Step 6: Monitor the Workflow

1. **Check Order Status**:
```bash
curl http://localhost:8003/api/orders/1
```

2. **Check ONAP Orchestration**:
```bash
curl http://localhost:8006/api/orchestrate/services
```

3. **View Alarms**:
```bash
curl http://localhost:8007/api/alarms
```

4. **View Grafana Dashboard**:
   - Go to http://localhost:3000
   - Navigate to "OSS/BSS Service Health" dashboard

### Step 7: Run Integration Tests
```bash
cd ../../tests
./integration_smoke_test.sh
```

## Detailed Service Information

### Service Ports
| Service | Port | Health Check |
|---------|------|--------------|
| Customer Service | 8001 | http://localhost:8001/health |
| Catalog Service | 8002 | http://localhost:8002/health |
| Order Service | 8003 | http://localhost:8003/health |
| Billing Service | 8004 | http://localhost:8004/health |
| ONAP Integration | 8006 | http://localhost:8006/health |
| Alarm Manager | 8007 | http://localhost:8007/health |
| Assurance Service | 8008 | http://localhost:8008/health |
| Frontend | 8080 | http://localhost:8080 |
| Grafana | 3000 | http://localhost:3000 |
| Prometheus | 9090 | http://localhost:9090 |
| PostgreSQL | 5432 | - |
| Kafka | 9092 | - |

## Troubleshooting

### Port Already in Use
```bash
# Find and kill process using port
lsof -ti:8080 | xargs kill -9

# Or change ports in docker-compose.yml
```

### Services Not Starting
```bash
# Check logs
docker-compose logs <service-name>

# Example
docker-compose logs order-service
```

### Kafka Connection Issues
```bash
# Kafka takes ~30 seconds to start
# Wait and check logs
docker-compose logs kafka

# Restart if needed
docker-compose restart kafka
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

### Out of Memory
```bash
# Reduce service replicas or stop unused services
docker-compose stop monitoring-simulator billing-service
```

## Stopping Services

### Stop All Services
```bash
docker-compose down
```

### Stop and Remove Volumes (Clean Slate)
```bash
docker-compose down -v
```

### Stop Specific Service
```bash
docker-compose stop order-service
```

## Development Mode

### Rebuild After Code Changes
```bash
docker-compose up -d --build <service-name>
```

### View Live Logs
```bash
docker-compose logs -f order-service
```

### Access Database
```bash
docker exec -it oss-postgres psql -U ossuser -d ossdb
```

### Access Kafka
```bash
# List topics
docker exec -it oss-kafka kafka-topics --list --bootstrap-server localhost:9092

# Consume messages
docker exec -it oss-kafka kafka-console-consumer \
  --bootstrap-server localhost:9092 \
  --topic order.created \
  --from-beginning
```

## Resource Requirements

### Minimum Configuration
- 8 GB RAM
- 4 vCPU
- 10 GB disk

### Recommended Configuration
- 16 GB RAM
- 8 vCPU
- 20 GB disk

### Memory Usage by Service
- PostgreSQL: ~200 MB
- Kafka + Zookeeper: ~1 GB
- Each microservice: ~100-200 MB
- Prometheus: ~500 MB
- Grafana: ~200 MB
- Frontend: ~50 MB

Total: ~3-4 GB

## Next Steps

1. Review [Architecture Documentation](architecture.md)
2. Explore [API Specification](api_spec.yaml)
3. Check [Grading Checklist](grading_checklist.md)
4. Practice [Demo Script](../demo/demo_script.txt)
5. For production deployment, see [AWS Setup Guide](setup_aws.md)
