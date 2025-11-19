#!/usr/bin/env python3
import os
import json
import time
import uuid
import logging
import threading
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from kafka import KafkaProducer
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuration
KAFKA_BROKERS = os.getenv('KAFKA_BROKERS', 'localhost:9092').split(',')
MODE = os.getenv('MODE', 'mock')  # 'mock' or 'real'
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8006))

# Prometheus metrics
orchestration_counter = Counter('onap_orchestrations_total', 'Total orchestrations')
orchestration_success = Counter('onap_orchestrations_success', 'Successful orchestrations')
orchestration_failures = Counter('onap_orchestrations_failures', 'Failed orchestrations')

# In-memory store for mock mode
orchestration_requests = {}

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

def simulate_orchestration(request_id, order_id, service_id):
    """Simulate ONAP orchestration workflow"""
    time.sleep(5)  # Simulate deployment time
    
    # 90% success rate for demo
    import random
    success = random.random() < 0.9
    
    if success:
        orchestration_requests[request_id]['status'] = 'completed'
        orchestration_requests[request_id]['deployment_id'] = f"vnf-{uuid.uuid4().hex[:8]}"
        orchestration_success.inc()
        
        # Publish success event
        producer = get_kafka_producer()
        if producer:
            try:
                producer.send('service.deployed', {
                    'request_id': request_id,
                    'order_id': order_id,
                    'service_id': service_id,
                    'deployment_id': orchestration_requests[request_id]['deployment_id'],
                    'status': 'completed',
                    'timestamp': datetime.utcnow().isoformat()
                })
                producer.flush(timeout=5)
                logger.info(f"Service deployed: {request_id}")
            except Exception as e:
                logger.error(f"Kafka publish failed: {e}")
    else:
        orchestration_requests[request_id]['status'] = 'failed'
        orchestration_requests[request_id]['error'] = 'Deployment timeout'
        orchestration_failures.inc()
        
        # Publish failure event
        producer = get_kafka_producer()
        if producer:
            try:
                producer.send('service.deployment.failed', {
                    'request_id': request_id,
                    'order_id': order_id,
                    'service_id': service_id,
                    'error': 'Deployment timeout',
                    'timestamp': datetime.utcnow().isoformat()
                })
                producer.flush(timeout=5)
                logger.warning(f"Service deployment failed: {request_id}")
            except Exception as e:
                logger.error(f"Kafka publish failed: {e}")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'onap-integration', 'mode': MODE}), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/api/orchestrate/service', methods=['POST'])
def orchestrate_service():
    try:
        data = request.json
        order_id = data.get('order_id')
        service_id = data.get('service_id')
        customer_id = data.get('customer_id')

        if not all([order_id, service_id, customer_id]):
            return jsonify({'error': 'Missing required fields'}), 400

        request_id = f"onap-{uuid.uuid4().hex[:12]}"
        
        orchestration_counter.inc()
        
        # Store request
        orchestration_requests[request_id] = {
            'request_id': request_id,
            'order_id': order_id,
            'service_id': service_id,
            'customer_id': customer_id,
            'status': 'in_progress',
            'created_at': datetime.utcnow().isoformat()
        }

        # Start async orchestration
        thread = threading.Thread(
            target=simulate_orchestration,
            args=(request_id, order_id, service_id)
        )
        thread.daemon = True
        thread.start()

        logger.info(f"Orchestration started: {request_id} for order {order_id}")

        return jsonify({
            'request_id': request_id,
            'status': 'in_progress',
            'message': 'Service orchestration initiated'
        }), 200

    except Exception as e:
        logger.error(f"Orchestration failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orchestrate/service/<request_id>', methods=['GET'])
def get_orchestration_status(request_id):
    try:
        if request_id not in orchestration_requests:
            return jsonify({'error': 'Request not found'}), 404

        return jsonify(orchestration_requests[request_id]), 200

    except Exception as e:
        logger.error(f"Get status failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orchestrate/services', methods=['GET'])
def list_orchestrations():
    try:
        return jsonify(list(orchestration_requests.values())), 200
    except Exception as e:
        logger.error(f"List orchestrations failed: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=SERVICE_PORT, debug=False)
