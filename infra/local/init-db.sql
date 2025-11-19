-- Initialize OSS/BSS Database Schema

-- Customers Table
CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(50),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Service Catalog Table
CREATE TABLE IF NOT EXISTS service_catalog (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    type VARCHAR(100),
    price DECIMAL(10, 2),
    sla_target DECIMAL(5, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Service Orders Table
CREATE TABLE IF NOT EXISTS service_orders (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    service_id INTEGER REFERENCES service_catalog(id),
    status VARCHAR(50) DEFAULT 'pending',
    onap_request_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Service Instances Table
CREATE TABLE IF NOT EXISTS service_instances (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES service_orders(id),
    service_id INTEGER REFERENCES service_catalog(id),
    customer_id INTEGER REFERENCES customers(id),
    status VARCHAR(50) DEFAULT 'provisioning',
    deployment_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Alarms Table
CREATE TABLE IF NOT EXISTS alarms (
    id SERIAL PRIMARY KEY,
    service_instance_id INTEGER REFERENCES service_instances(id),
    severity VARCHAR(50),
    type VARCHAR(100),
    message TEXT,
    source VARCHAR(255),
    acknowledged BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

-- SLA Metrics Table
CREATE TABLE IF NOT EXISTS sla_metrics (
    id SERIAL PRIMARY KEY,
    service_instance_id INTEGER REFERENCES service_instances(id),
    metric_name VARCHAR(100),
    metric_value DECIMAL(10, 2),
    threshold DECIMAL(10, 2),
    status VARCHAR(50),
    measured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Billing Records Table
CREATE TABLE IF NOT EXISTS billing_records (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    service_instance_id INTEGER REFERENCES service_instances(id),
    amount DECIMAL(10, 2),
    billing_period VARCHAR(50),
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert Sample Data
INSERT INTO customers (name, email, phone, address) VALUES
    ('Acme Corporation', 'admin@acme.com', '+1-555-0100', '123 Business St, Tech City'),
    ('Global Telecom Inc', 'ops@globaltel.com', '+1-555-0200', '456 Network Ave, Cloud Town');

INSERT INTO service_catalog (name, description, type, price, sla_target) VALUES
    ('5G Network Slice', 'Dedicated 5G network slice with guaranteed bandwidth', 'network', 5000.00, 99.99),
    ('VoLTE Service', 'Voice over LTE with HD calling', 'voice', 1500.00, 99.95),
    ('IoT Connectivity', 'Massive IoT device connectivity platform', 'iot', 3000.00, 99.90),
    ('Edge Computing', 'Multi-access edge computing resources', 'compute', 8000.00, 99.99);

-- Create indexes for performance
CREATE INDEX idx_orders_customer ON service_orders(customer_id);
CREATE INDEX idx_orders_status ON service_orders(status);
CREATE INDEX idx_instances_customer ON service_instances(customer_id);
CREATE INDEX idx_alarms_instance ON alarms(service_instance_id);
CREATE INDEX idx_alarms_severity ON alarms(severity);
CREATE INDEX idx_sla_instance ON sla_metrics(service_instance_id);
