#!/usr/bin/env python3
import os
import json
import time
import random
import logging
from datetime import datetime
from kafka import KafkaProducer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KAFKA_BROKERS = os.getenv('KAFKA_BROKERS', 'localhost:9092').split(',')
ALARM_INTERVAL = int(os.getenv('ALARM_INTERVAL', 30))

def get_producer():
    for attempt in range(10):
        try:
            producer = KafkaProducer(
                bootstrap_servers=KAFKA_BROKERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            logger.info("Kafka producer connected")
            return producer
        except Exception as e:
            logger.warning(f"Connection attempt {attempt + 1} failed: {e}")
            time.sleep(5)
    raise Exception("Failed to connect to Kafka")

def generate_alarm():
    """Generate SNMP-style monitoring alarms"""
    severities = ['info', 'warning', 'minor', 'major', 'critical']
    alarm_types = ['cpu_high', 'memory_high', 'disk_full', 'network_latency', 'service_down']
    
    severity = random.choice(severities)
    alarm_type = random.choice(alarm_types)
    
    return {
        'severity': severity,
        'type': alarm_type,
        'message': f'{alarm_type.replace("_", " ").title()} detected',
        'source': f'device-{random.randint(1, 10)}',
        'service_instance_id': random.randint(1, 5) if random.random() > 0.3 else None,
        'timestamp': datetime.utcnow().isoformat(),
        'metrics': {
            'cpu_usage': random.uniform(0, 100),
            'memory_usage': random.uniform(0, 100),
            'disk_usage': random.uniform(0, 100)
        }
    }

def main():
    logger.info("Starting monitoring simulator...")
    producer = get_producer()
    
    while True:
        try:
            alarm = generate_alarm()
            producer.send('monitoring.alarms', alarm)
            producer.flush()
            logger.info(f"Generated alarm: {alarm['type']} ({alarm['severity']})")
            time.sleep(ALARM_INTERVAL)
        except Exception as e:
            logger.error(f"Error generating alarm: {e}")
            time.sleep(5)

if __name__ == '__main__':
    main()
