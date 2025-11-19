# OSS/BSS Architecture Documentation

## High-Level Architecture

```
┌─────────────┐
│   Customer  │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│                    Frontend Dashboard                    │
│                    (React + Nginx)                       │
└──────────────────────────┬──────────────────────────────┘
                           │
       ┌───────────────────┼───────────────────┐
       ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Customer   │    │   Catalog   │    │    Order    │
│  Service    │    │   Service   │    │   Service   │
└─────────────┘    └─────────────┘    └──────┬──────┘
                                              │
                                              ▼
                                    ┌─────────────────┐
                                    │ ONAP Integration│
                                    │   (Mock/Real)   │
                                    └────────┬────────┘
                                             │
                    ┌────────────────────────┼────────────────┐
                    ▼                        ▼                ▼
            ┌──────────────┐        ┌──────────────┐  ┌──────────────┐
            │   Billing    │        │  Monitoring  │  │    Kafka     │
            │   Service    │        │  Simulator   │  │   Cluster    │
            └──────────────┘        └──────────────┘  └──────┬───────┘
                                                              │
                    ┌─────────────────────────────────────────┤
                    ▼                                         ▼
            ┌──────────────┐                          ┌──────────────┐
            │    Alarm     │                          │  Assurance   │
            │   Manager    │                          │   Service    │
            └──────────────┘                          └──────────────┘
                    │                                         │
                    └─────────────────┬───────────────────────┘
                                      ▼
                            ┌──────────────────┐
                            │   PostgreSQL     │
                            │    Database      │
                            └──────────────────┘
                                      │
                    ┌─────────────────┼─────────────────┐
                    ▼                 ▼                 ▼
            ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
            │  Prometheus  │  │   Grafana    │  │  Monitoring  │
            │   Metrics    │  │  Dashboard   │  │   & Alerts   │
            └──────────────┘  └──────────────┘  └──────────────┘
```

## Component Descriptions

### Frontend Layer
- **Dashboard (React)**: User interface for service ordering and monitoring
- **Port**: 8080
- **Technology**: React 18, Axios, Recharts

### BSS Layer (Business Support Systems)
- **Customer Service** (Port 8001): Customer management and JWT authentication
- **Catalog Service** (Port 8002): Service catalog and pricing
- **Order Service** (Port 8003): Order management and orchestration trigger
- **Billing Service** (Port 8004): Billing record generation

### OSS Layer (Operations Support Systems)
- **ONAP Integration** (Port 8006): Service orchestration (mock or real ONAP)
- **Alarm Manager** (Port 8007): Alarm correlation and processing
- **Assurance Service** (Port 8008): SLA monitoring and compliance

### Infrastructure Layer
- **PostgreSQL**: Persistent data storage
- **Kafka**: Event streaming backbone
- **Prometheus**: Metrics collection
- **Grafana**: Visualization and dashboards

## Sequence Diagram: End-to-End Service Ordering

```
Customer → Dashboard → Order Service → ONAP → Kafka → Alarm Manager → Assurance → Dashboard
    │          │            │            │       │          │              │          │
    │  Select  │            │            │       │          │              │          │
    │  Service │            │            │       │          │              │          │
    ├─────────>│            │            │       │          │              │          │
    │          │  POST      │            │       │          │              │          │
    │          │  /orders   │            │       │          │              │          │
    │          ├───────────>│            │       │          │              │          │
    │          │            │ Orchestrate│       │          │              │          │
    │          │            ├───────────>│       │          │              │          │
    │          │            │            │ Deploy│          │              │          │
    │          │            │            ├──────>│          │              │          │
    │          │            │            │       │ Alarm    │              │          │
    │          │            │            │       ├─────────>│              │          │
    │          │            │            │       │          │ Correlate    │          │
    │          │            │            │       │          ├─────────────>│          │
    │          │            │            │       │          │              │ SLA Check│
    │          │            │            │       │          │              ├─────────>│
    │          │            │            │       │          │              │          │
    │          │<───────────────────────────────────────────────────────────────────┤
    │<─────────┤            │            │       │          │              │          │
    │  Update  │            │            │       │          │              │          │
```

## Data Flow

### 1. Order Creation Flow
1. Customer selects service from catalog
2. Order service creates order record in PostgreSQL
3. Order service calls ONAP orchestration endpoint
4. Order service publishes `order.created` event to Kafka
5. Billing service consumes event and creates billing record

### 2. Service Deployment Flow
1. ONAP receives orchestration request
2. ONAP simulates VNF deployment (5-10 seconds)
3. ONAP publishes `service.deployed` or `service.deployment.failed` to Kafka
4. Monitoring simulator begins generating device metrics

### 3. Alarm Processing Flow
1. Monitoring simulator publishes SNMP-style alarms to `monitoring.alarms` topic
2. Alarm manager consumes alarms
3. Alarm manager stores alarms in PostgreSQL
4. Alarm manager correlates alarms and publishes to `alarms.correlated` topic
5. Assurance service evaluates SLA compliance

### 4. Assurance Flow
1. Assurance service consumes correlated alarms
2. Checks alarm severity against SLA thresholds
3. If SLA violated, publishes `service.status` update
4. Dashboard polls for status updates and displays

## Kafka Topics

| Topic | Producer | Consumer | Purpose |
|-------|----------|----------|---------|
| `order.created` | Order Service | Billing Service | Order notifications |
| `service.deployed` | ONAP Integration | Billing, Dashboard | Deployment success |
| `service.deployment.failed` | ONAP Integration | Alarm Manager | Deployment failures |
| `monitoring.alarms` | Monitoring Simulator | Alarm Manager | Device alarms |
| `alarms.correlated` | Alarm Manager | Assurance Service | Correlated alarms |
| `service.status` | Assurance Service | Dashboard | Service status updates |

## Database Schema

### Key Tables
- **customers**: Customer information
- **service_catalog**: Available services and pricing
- **service_orders**: Customer orders
- **service_instances**: Deployed service instances
- **alarms**: System alarms
- **sla_metrics**: SLA compliance metrics
- **billing_records**: Billing transactions

## Technology Stack

### Backend Services
- **Language**: Python 3.11
- **Framework**: Flask 3.0
- **Database Driver**: psycopg2
- **Messaging**: kafka-python
- **Metrics**: prometheus-client

### Frontend
- **Framework**: React 18
- **HTTP Client**: Axios
- **Charts**: Recharts
- **Server**: Nginx

### Infrastructure
- **Container**: Docker
- **Orchestration**: Docker Compose (local), Kubernetes (optional)
- **Database**: PostgreSQL 15
- **Message Broker**: Apache Kafka 7.5
- **Monitoring**: Prometheus + Grafana

## Deployment Modes

### Local Mode (Development)
- Single VM with 8-16 GB RAM
- Docker Compose orchestration
- ONAP mock for lightweight operation
- Suitable for demos and development

### AWS Mode (Production)
- Multi-AZ deployment
- Amazon RDS for PostgreSQL
- Amazon MSK for Kafka
- ECS/EKS for container orchestration
- CloudWatch for monitoring

## Security Considerations

### Authentication
- JWT tokens for API authentication
- Token expiry: 24 hours
- Secret key management via environment variables

### Network Security
- Internal service communication via Docker network
- External access only through frontend and API gateway
- HTTPS recommended for production (not in demo)

### Data Security
- Database credentials in environment variables
- AWS Secrets Manager for production secrets
- No hardcoded credentials in code

## Scalability

### Horizontal Scaling
- All services are stateless (except databases)
- Can scale to multiple replicas
- Kafka provides distributed messaging
- PostgreSQL can use read replicas

### Performance Optimization
- Database indexes on frequently queried fields
- Kafka batching for high throughput
- Connection pooling for database
- Caching layer (Redis) can be added

## Monitoring & Observability

### Metrics (Prometheus)
- Service health checks
- Request rates and latencies
- Error rates
- Business metrics (orders, alarms, SLA violations)

### Dashboards (Grafana)
- Service health overview
- Alarm trends
- SLA compliance
- System resource utilization

### Logging
- Structured logging to stdout
- Log aggregation (ELK stack) recommended for production
- Correlation IDs for request tracing

## Known Limitations

1. **ONAP Mock**: Simplified orchestration logic, not full ONAP
2. **Single Kafka Broker**: Not HA in local mode
3. **No Authentication**: Simplified JWT for demo purposes
4. **No TLS**: HTTP only in local mode
5. **In-Memory State**: ONAP mock loses state on restart
6. **No Circuit Breakers**: Basic retry logic only
7. **No Rate Limiting**: Should be added for production

## Future Enhancements

1. Full ONAP integration with SO, SDC, A&AI
2. OpenNMS integration for real network monitoring
3. Machine learning for SLA prediction
4. Advanced alarm correlation rules
5. Multi-tenancy support
6. API gateway (Kong, Ambassador)
7. Service mesh (Istio, Linkerd)
8. CI/CD pipeline (GitHub Actions, Jenkins)

## References

- [ONAP Documentation](https://docs.onap.org/)
- [Apache Kafka](https://kafka.apache.org/documentation/)
- [Prometheus Best Practices](https://prometheus.io/docs/practices/)
- [React Documentation](https://react.dev/)
