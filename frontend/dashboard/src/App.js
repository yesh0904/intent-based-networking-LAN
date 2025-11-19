import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8003';

function App() {
  const [orders, setOrders] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [catalog, setCatalog] = useState([]);
  const [selectedCustomer, setSelectedCustomer] = useState('');
  const [selectedService, setSelectedService] = useState('');

  useEffect(() => {
    fetchOrders();
    fetchCustomers();
    fetchCatalog();
    const interval = setInterval(fetchOrders, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchOrders = async () => {
    try {
      const response = await axios.get(`${API_BASE}/api/orders`);
      setOrders(response.data);
    } catch (error) {
      console.error('Failed to fetch orders:', error);
    }
  };

  const fetchCustomers = async () => {
    try {
      const response = await axios.get('http://localhost:8001/api/customers');
      setCustomers(response.data);
    } catch (error) {
      console.error('Failed to fetch customers:', error);
    }
  };

  const fetchCatalog = async () => {
    try {
      const response = await axios.get('http://localhost:8002/api/catalog');
      setCatalog(response.data);
    } catch (error) {
      console.error('Failed to fetch catalog:', error);
    }
  };

  const createOrder = async () => {
    if (!selectedCustomer || !selectedService) {
      alert('Please select customer and service');
      return;
    }

    try {
      await axios.post(`${API_BASE}/api/orders`, {
        customer_id: parseInt(selectedCustomer),
        service_id: parseInt(selectedService)
      });
      fetchOrders();
      setSelectedCustomer('');
      setSelectedService('');
    } catch (error) {
      console.error('Failed to create order:', error);
      alert('Failed to create order');
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: '#ffa500',
      orchestrating: '#2196f3',
      completed: '#4caf50',
      failed: '#f44336'
    };
    return colors[status] || '#999';
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>OSS/BSS Service Management Dashboard</h1>
      </header>

      <div className="container">
        <div className="card">
          <h2>Create New Service Order</h2>
          <div className="form">
            <select value={selectedCustomer} onChange={(e) => setSelectedCustomer(e.target.value)}>
              <option value="">Select Customer</option>
              {customers.map(c => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>

            <select value={selectedService} onChange={(e) => setSelectedService(e.target.value)}>
              <option value="">Select Service</option>
              {catalog.map(s => (
                <option key={s.id} value={s.id}>{s.name} - ${s.price}</option>
              ))}
            </select>

            <button onClick={createOrder}>Create Order</button>
          </div>
        </div>

        <div className="card">
          <h2>Service Orders</h2>
          <div className="orders-list">
            {orders.length === 0 ? (
              <p>No orders yet</p>
            ) : (
              orders.map(order => (
                <div key={order.id} className="order-item">
                  <div className="order-header">
                    <span className="order-id">Order #{order.id}</span>
                    <span 
                      className="order-status" 
                      style={{ backgroundColor: getStatusColor(order.status) }}
                    >
                      {order.status}
                    </span>
                  </div>
                  <div className="order-details">
                    <p><strong>Customer:</strong> {order.customer_name}</p>
                    <p><strong>Service:</strong> {order.service_name}</p>
                    <p><strong>Created:</strong> {new Date(order.created_at).toLocaleString()}</p>
                    {order.onap_request_id && (
                      <p><strong>ONAP Request:</strong> {order.onap_request_id}</p>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="card">
          <h2>Quick Links</h2>
          <div className="links">
            <a href="http://localhost:3000" target="_blank" rel="noopener noreferrer">
              Grafana Dashboard
            </a>
            <a href="http://localhost:9090" target="_blank" rel="noopener noreferrer">
              Prometheus Metrics
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
