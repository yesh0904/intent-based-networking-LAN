#!/usr/bin/env python3
import os
import json
import time
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from kafka import KafkaProducer
import requests
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import jwt

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://ossuser:osspass123@localhost:5432/ossdb')
KAFKA_BROKERS = os.getenv('KAFKA_BROKERS', 'localhost:9092').split(',')
ONAP_URL = os.getenv('ONAP_URL', 'http://localhost:8006')
JWT_SECRET = os.getenv('JWT_SECRET', 'demo-secret-key')
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8003))

# Prometheus metrics
order_counter = Counter('order_service_orders_total', 'Total orders created')
order_duration = Histogram('order_service_duration_seconds', 'Order processing duration')
order_errors = Counter('order_service_errors_total', 'Total order errors')

# Kafka producer
kafka_producer = None

def get_kafka_producer():
    global kafka_producer
    if kafka_producer is None:
        for attempt in range(5):
            try:
                kafka_producer = KafkaProducer(
                    bootstrap_servers=KAFKA_BROKERS,
                    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                    max_block_ms=5000
                )
                logger.info("Kafka producer connected")
                break
            except Exception as e:
                logger.warning(f"Kafka connection attempt {attempt + 1} failed: {e}")
                time.sleep(2)
    return kafka_producer

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def verify_token(token):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return payload
    except:
        return None

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'order-service'}), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/api/orders', methods=['POST'])
@order_duration.time()
def create_order():
    try:
        # Simple auth check (demo mode allows bypass)
        auth_header = request.headers.get('Authorization', '')
        if auth_header and not verify_token(auth_header.replace('Bearer ', '')):
            return jsonify({'error': 'Invalid token'}), 401

        data = request.json
        customer_id = data.get('customer_id')
        service_id = data.get('service_id')

        if not customer_id or not service_id:
            return jsonify({'error': 'customer_id and service_id required'}), 400

        conn = get_db_connection()
        cur = conn.cursor()

        # Create order
        cur.execute(
            "INSERT INTO service_orders (customer_id, service_id, status) VALUES (%s, %s, %s) RETURNING id",
            (customer_id, service_id, 'pending')
        )
        order_id = cur.fetchone()['id']
        conn.commit()

        order_counter.inc()
        logger.info(f"Order {order_id} created for customer {customer_id}")

        # Trigger ONAP orchestration with retry
        onap_request_id = None
        for attempt in range(3):
            try:
                response = requests.post(
                    f"{ONAP_URL}/api/orchestrate/service",
                    json={
                        'order_id': order_id,
                        'service_id': service_id,
                        'customer_id': customer_id
                    },
                    timeout=10
                )
                if response.status_code == 200:
                    onap_data = response.json()
                    onap_request_id = onap_data.get('request_id')
                    logger.info(f"ONAP orchestration triggered: {onap_request_id}")
                    break
            except Exception as e:
                logger.warning(f"ONAP call attempt {attempt + 1} failed: {e}")
                if attempt < 2:
                    time.sleep(1)

        # Update order with ONAP request ID
        if onap_request_id:
            cur.execute(
                "UPDATE service_orders SET onap_request_id = %s, status = %s WHERE id = %s",
                (onap_request_id, 'orchestrating', order_id)
            )
            conn.commit()

        # Publish to Kafka
        producer = get_kafka_producer()
        if producer:
            try:
                producer.send('order.created', {
                    'order_id': order_id,
                    'customer_id': customer_id,
                    'service_id': service_id,
                    'onap_request_id': onap_request_id,
                    'timestamp': datetime.utcnow().isoformat()
                })
                producer.flush(timeout=5)
            except Exception as e:
                logger.error(f"Kafka publish failed: {e}")

        cur.close()
        conn.close()

        return jsonify({
            'order_id': order_id,
            'status': 'orchestrating' if onap_request_id else 'pending',
            'onap_request_id': onap_request_id
        }), 201

    except Exception as e:
        order_errors.inc()
        logger.error(f"Order creation failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT o.*, c.name as customer_name, s.name as service_name
            FROM service_orders o
            JOIN customers c ON o.customer_id = c.id
            JOIN service_catalog s ON o.service_id = s.id
            WHERE o.id = %s
        """, (order_id,))
        order = cur.fetchone()
        cur.close()
        conn.close()

        if not order:
            return jsonify({'error': 'Order not found'}), 404

        return jsonify(dict(order)), 200

    except Exception as e:
        logger.error(f"Get order failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders', methods=['GET'])
def list_orders():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT o.*, c.name as customer_name, s.name as service_name
            FROM service_orders o
            JOIN customers c ON o.customer_id = c.id
            JOIN service_catalog s ON o.service_id = s.id
            ORDER BY o.created_at DESC
            LIMIT 100
        """)
        orders = cur.fetchall()
        cur.close()
        conn.close()

        return jsonify([dict(order) for order in orders]), 200

    except Exception as e:
        logger.error(f"List orders failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    try:
        data = request.json
        status = data.get('status')

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE service_orders SET status = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
            (status, order_id)
        )
        conn.commit()
        cur.close()
        conn.close()

        logger.info(f"Order {order_id} status updated to {status}")
        return jsonify({'order_id': order_id, 'status': status}), 200

    except Exception as e:
        logger.error(f"Update order status failed: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=SERVICE_PORT, debug=False)
