#!/usr/bin/env python3
import os
import logging
from flask import Flask, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

DATABASE_URL = os.getenv('DATABASE_URL')
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8002))

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'catalog-service'}), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/api/catalog', methods=['GET'])
def list_services():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM service_catalog ORDER BY name")
        services = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify([dict(s) for s in services]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/catalog/<int:service_id>', methods=['GET'])
def get_service(service_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM service_catalog WHERE id = %s", (service_id,))
        service = cur.fetchone()
        cur.close()
        conn.close()
        if not service:
            return jsonify({'error': 'Service not found'}), 404
        return jsonify(dict(service)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=SERVICE_PORT, debug=False)
