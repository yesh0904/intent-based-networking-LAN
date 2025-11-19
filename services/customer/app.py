#!/usr/bin/env python3
import os
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
import jwt
from datetime import datetime, timedelta
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

DATABASE_URL = os.getenv('DATABASE_URL')
JWT_SECRET = os.getenv('JWT_SECRET', 'demo-secret-key')
SERVICE_PORT = int(os.getenv('SERVICE_PORT', 8001))

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'customer-service'}), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/api/customers', methods=['GET'])
def list_customers():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers ORDER BY created_at DESC")
        customers = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify([dict(c) for c in customers]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/customers/<int:customer_id>', methods=['GET'])
def get_customer(customer_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id = %s", (customer_id,))
        customer = cur.fetchone()
        cur.close()
        conn.close()
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404
        return jsonify(dict(customer)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/token', methods=['POST'])
def generate_token():
    """Generate JWT token for demo purposes"""
    data = request.json
    customer_id = data.get('customer_id', 1)
    token = jwt.encode({
        'customer_id': customer_id,
        'exp': datetime.utcnow() + timedelta(hours=24)
    }, JWT_SECRET, algorithm='HS256')
    return jsonify({'token': token}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=SERVICE_PORT, debug=False)
