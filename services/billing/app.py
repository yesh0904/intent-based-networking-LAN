#!/usr/bin/env python3
import os
import json
import logging
import threading
from flask import Flask, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from kafka import KafkaConsumer
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

DATABASE_URL = os.getenv('DATABASE_URL')
KAFKA_BROKERS = os.getenv('KAFKA_BROKERS', 'localhost:9092').split(',')
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8004))

billing_counter = Counter('billing_records_total', 'Total billing records created')

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def process_billing_events():
    """Listen for service deployment events and create billing records"""
    logger.info("Starting billing event consumer...")
    consumer = None
    
    while consumer is None:
        try:
            consumer = KafkaConsumer(
                'service.deployed',
                bootstrap_servers=KAFKA_BROKERS,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                group_id='billing-service-group',
                auto_offset_reset='latest'
            )
            logger.info("Kafka consumer connected")
        except Exception as e:
            logger.warning(f"Kafka connection failed: {e}")
            import time
            time.sleep(5)
    
    for message in consumer:
        try:
            event = message.value
            logger.info(f"Processing billing event: {event}")
            # Create billing record logic here
            billing_counter.inc()
        except Exception as e:
            logger.error(f"Billing processing error: {e}")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'billing-service'}), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

threading.Thread(target=process_billing_events, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=SERVICE_PORT, debug=False)
