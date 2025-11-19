#!/usr/bin/env python3
import os
import json
import logging
import threading
from flask import Flask, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from kafka import KafkaConsumer, KafkaProducer
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

DATABASE_URL = os.getenv('DATABASE_URL')
KAFKA_BROKERS = os.getenv('KAFKA_BROKERS', 'localhost:9092').split(',')
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8008))

sla_violations = Counter('assurance_sla_violations_total', 'Total SLA violations')

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def process_assurance():
    """Monitor alarms and evaluate SLA compliance"""
    logger.info("Starting assurance engine...")
    consumer = None
    producer = None
    
    while consumer is None:
        try:
            consumer = KafkaConsumer(
                'alarms.correlated',
                bootstrap_servers=KAFKA_BROKERS,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                group_id='assurance-service-group',
                auto_offset_reset='latest'
            )
            producer = KafkaProducer(
                bootstrap_servers=KAFKA_BROKERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            logger.info("Kafka connected")
        except Exception as e:
            logger.warning(f"Kafka connection failed: {e}")
            import time
            time.sleep(5)
    
    for message in consumer:
        try:
            alarm = message.value
            logger.info(f"Evaluating SLA for alarm: {alarm}")
            
            # Check if alarm indicates SLA violation
            if alarm.get('severity') in ['critical', 'major']:
                sla_violations.inc()
                
                # Publish SLA status update
                producer.send('service.status', {
                    'service_instance_id': alarm.get('service_instance_id'),
                    'status': 'degraded',
                    'reason': 'SLA violation detected'
                })
                producer.flush()
                
        except Exception as e:
            logger.error(f"Assurance processing error: {e}")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'assurance-service'}), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

threading.Thread(target=process_assurance, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=SERVICE_PORT, debug=False)
