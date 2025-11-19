# Order Service

## Overview

The Order Service is the central component of the BSS layer, responsible for managing service orders and triggering ONAP orchestration.

## Features

- Create and manage service orders
- Trigger ONAP orchestration
- Publish order events to Kafka
- Track order status
- REST API with OpenAPI documentation
- Prometheus metrics export
- JWT authentication support

## API Endpoints

### Create Order
```bash
POST /api/orders
Content-Type: application/json

{
  "customer_id": 1,
  "service_id": 1
}
```

### Get Order
```bash
GET /api/orders/{order_id}
```

### List Orders
```bash
GET /api/orders
```

### Update Order Status
```bash
PUT /api/orders/{order_id}/status
Content-Type: application/json

{
  "status": "completed"
}
```

## Environment Variables

- `DATABASE_URL`: PostgreSQL connection string
- `KAFKA_BROKERS`: Comma-separated Kafka broker addresses
- `ONAP_URL`: ONAP integration service URL
- `JWT_SECRET`: Secret key for JWT validation
- `SERVICE_PORT`: Port to listen on (default: 8003)

## Dependencies

- Flask 3.0
- psycopg2-binary 2.9.9
- kafka-python 2.0.2
- requests 2.31.0
- pyjwt 2.8.0
- prometheus-client 0.19.0

## Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://ossuser:osspass123@localhost:5432/ossdb"
export KAFKA_BROKERS="localhost:9092"
export ONAP_URL="http://localhost:8006"

# Run service
python app.py
```

## Running Tests

```bash
python -m pytest test_order.py -v
```

## Docker

```bash
# Build image
docker build -t oss-order-service .

# Run container
docker run -p 8003:8003 \
  -e DATABASE_URL="postgresql://..." \
  -e KAFKA_BROKERS="kafka:29092" \
  oss-order-service
```

## Metrics

Prometheus metrics available at `/metrics`:

- `order_service_orders_total`: Total orders created
- `order_service_duration_seconds`: Order processing duration
- `order_service_errors_total`: Total order errors

## Health Check

```bash
curl http://localhost:8003/health
```

## Architecture

The Order Service follows these patterns:

1. **Retry Logic**: Retries ONAP calls up to 3 times with exponential backoff
2. **Event Publishing**: Publishes order events to Kafka for downstream processing
3. **Database Transactions**: Uses transactions for data consistency
4. **Error Handling**: Comprehensive error handling with logging

## Workflow

1. Receive order request via REST API
2. Validate customer and service IDs
3. Create order record in database
4. Call ONAP orchestration endpoint
5. Update order with ONAP request ID
6. Publish order.created event to Kafka
7. Return order ID and status to client

## Troubleshooting

### Database Connection Errors
- Verify DATABASE_URL is correct
- Check PostgreSQL is running
- Ensure database schema is initialized

### Kafka Connection Errors
- Wait 30-60 seconds for Kafka to initialize
- Verify KAFKA_BROKERS address
- Check Kafka container logs

### ONAP Integration Errors
- Verify ONAP_URL is correct
- Check ONAP service is running
- Review retry logic in logs
