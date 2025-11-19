#!/usr/bin/env python3
import unittest
from unittest.mock import patch, MagicMock
import json
from app import app

class TestOrderService(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    @patch('app.get_db_connection')
    @patch('app.get_kafka_producer')
    @patch('app.requests.post')
    def test_create_order_success(self, mock_post, mock_kafka, mock_db):
        # Mock database
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchone.return_value = {'id': 1}
        mock_conn.cursor.return_value = mock_cur
        mock_db.return_value = mock_conn

        # Mock ONAP response
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {'request_id': 'onap-123'}

        # Mock Kafka
        mock_producer = MagicMock()
        mock_kafka.return_value = mock_producer

        response = self.app.post('/api/orders',
                                  data=json.dumps({'customer_id': 1, 'service_id': 1}),
                                  content_type='application/json')

        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['order_id'], 1)
        self.assertIn('status', data)

    def test_create_order_missing_fields(self):
        response = self.app.post('/api/orders',
                                  data=json.dumps({'customer_id': 1}),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_health_endpoint(self):
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')

if __name__ == '__main__':
    unittest.main()
