#!/usr/bin/env python3
import os
import json
import logging
import threading
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from kafka import KafkaConsumer, KafkaProducer
from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://ossuser:osspass123@localhost:5432/ossdb')
KAFKA_BROKERS = os.getenv('KAFKA_BROKERS', 'localhost:9092').split(',')
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8007))

# Prometheus metrics
alarm_counter = Counter('alarm_manager_alarms_total', 'Total alarms processed', ['severity'])
active_alarms = Gauge('alarm_manager_active_alarms', 'Active alarms', ['severity'])

kafka_consumer = None
kafka_producer = None

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def get_kafka_producer():
    global kafka_producer
    if kafka_producer is None:
        kafka_producer = KafkaProducer(
            bootstrap_servers=KAFKA_BROKERS,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
    return kafka_producer

def process_alarms():
    """Background thread to consume alarms from Kafka"""
    global kafka_consumer
    
    logger.info("Starting alarm consumer...")
    
    while kafka_consumer is None:
        try:
            kafka_consumer = KafkaConsumer(
                'monitoring.alarms',
                'service.deployment.failed',
                bootstrap_servers=KAFKA_BROKERS,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                group_id='alarm-manager-group',
                auto_offset_reset='latest'
            )
            logger.info("Kafka consumer connected")
        except Exception as e:
            logger.warning(f"Kafka consumer connection failed: {e}")
            import time
            time.sleep(5)
    
    for message in kafka_consumer:
        try:
            alarm_data = message.value
            logger.info(f"Processing alarm: {alarm_data}")
            
            # Determine severity and type
            severity = alarm_data.get('severity', 'warning')
            alarm_type = alarm_data.get('type', 'generic')
            source = alarm_data.get('source', 'unknown')
            alarm_message = alarm_data.get('message', 'No message')
            service_instance_id = alarm_data.get('service_instance_id')
            
            # Store alarm in database
            conn = get_db_connection()
            cur = conn.cursor()
            
            cur.execute("""
                INSERT INTO alarms (service_instance_id, severity, type, message, source)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            """, (service_instance_id, severity, alarm_type, alarm_message, source))
            
            alarm_id = cur.fetchone()['id']
            conn.commit()
            cur.close()
            conn.close()
            
            # Update metrics
            alarm_counter.labels(severity=severity).inc()
            
            # Publish correlated alarm
            producer = get_kafka_producer()
            producer.send('alarms.correlated', {
                'alarm_id': alarm_id,
                'severity': severity,
                'type': alarm_type,
                'service_instance_id': service_instance_id,
                'timestamp': datetime.utcnow().isoformat()
            })
            producer.flush()
            
            logger.info(f"Alarm {alarm_id} stored and correlated")
            
        except Exception as e:
            logger.error(f"Alarm processing error: {e}")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'alarm-manager'}), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    # Update active alarms gauge
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT severity, COUNT(*) as count
            FROM alarms
            WHERE acknowledged = FALSE AND resolved_at IS NULL
            GROUP BY severity
        """)
        for row in cur.fetchall():
            active_alarms.labels(severity=row['severity']).set(row['count'])
        cur.close()
        conn.close()
    except Exception as e:
        logger.error(f"Metrics update failed: {e}")
    
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/api/alarms', methods=['GET'])
def get_alarms():
    try:
        severity = request.args.get('severity')
        limit = int(request.args.get('limit', 100))
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        if severity:
            cur.execute("""
                SELECT * FROM alarms
                WHERE severity = %s
                ORDER BY created_at DESC
                LIMIT %s
            """, (severity, limit))
        else:
            cur.execute("""
                SELECT * FROM alarms
                ORDER BY created_at DESC
                LIMIT %s
            """, (limit,))
        
        alarms = cur.fetchall()
        cur.close()
        conn.close()
        
        return jsonify([dict(alarm) for alarm in alarms]), 200
        
    except Exception as e:
        logger.error(f"Get alarms failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/alarms/<int:alarm_id>/acknowledge', methods=['POST'])
def acknowledge_alarm(alarm_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE alarms SET acknowledged = TRUE WHERE id = %s",
            (alarm_id,)
        )
        conn.commit()
        cur.close()
        conn.close()
        
        logger.info(f"Alarm {alarm_id} acknowledged")
        return jsonify({'alarm_id': alarm_id, 'acknowledged': True}), 200
        
    except Exception as e:
        logger.error(f"Acknowledge alarm failed: {e}")
        return jsonify({'error': str(e)}), 500

# Start alarm consumer in background thread
consumer_thread = threading.Thread(target=process_alarms, daemon=True)
consumer_thread.start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=SERVICE_PORT, debug=False)
