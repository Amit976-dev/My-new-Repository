-- Travel Invoice Generator Database Setup
-- Run this in MySQL (as root or with privileges)

CREATE DATABASE IF NOT EXISTS travel_invoice_db;
USE travel_invoice_db;

-- Customers table
CREATE TABLE IF NOT EXISTS customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(150),
    phone VARCHAR(20),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Invoices table
CREATE TABLE IF NOT EXISTS invoices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_number VARCHAR(50) UNIQUE NOT NULL,
    customer_id INT NOT NULL,
    invoice_date DATE NOT NULL,
    due_date DATE,
    subtotal DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    tax_rate DECIMAL(5, 2) DEFAULT 18.00,  -- GST % for India
    tax_amount DECIMAL(12, 2) DEFAULT 0.00,
    discount DECIMAL(12, 2) DEFAULT 0.00,
    total_amount DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    notes TEXT,
    status VARCHAR(20) DEFAULT 'Unpaid',  -- Unpaid, Paid, Cancelled
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
);

-- Invoice line items (flights, hotels, packages, transfers etc.)
CREATE TABLE IF NOT EXISTS invoice_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_id INT NOT NULL,
    description VARCHAR(255) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    unit_price DECIMAL(12, 2) NOT NULL,
    amount DECIMAL(12, 2) NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE
);

-- Company / Agency settings (single row)
CREATE TABLE IF NOT EXISTS agency_settings (
    id INT PRIMARY KEY DEFAULT 1,
    agency_name VARCHAR(150) DEFAULT 'ITVEDANT TRAVEL Agencies',
    address TEXT DEFAULT '123, MG Road, Andheri West, Mumbai - 400058',
    phone VARCHAR(30) DEFAULT '+91 98765 43210',
    email VARCHAR(100) DEFAULT 'info@dreamdestinations.in',
    gstin VARCHAR(20) DEFAULT '27AAAAA0000A1Z5',
    website VARCHAR(100) DEFAULT 'www.dreamdestinations.in',
    bank_name VARCHAR(100) DEFAULT 'HDFC Bank',
    account_no VARCHAR(30) DEFAULT '50200012345678',
    ifsc VARCHAR(20) DEFAULT 'HDFC0001234',
    logo_path VARCHAR(255) DEFAULT NULL
);

-- Insert default agency settings
INSERT IGNORE INTO agency_settings (id) VALUES (1);

-- Sample customer for testing
INSERT INTO customers (name, email, phone, address) VALUES 
('Rahul Sharma', 'rahul.sharma@gmail.com', '9876543210', 'Flat 12B, Sea View Apts, Bandra, Mumbai'),
('Priya Patel', 'priya.patel@outlook.com', '9123456789', '45, Park Street, Andheri East, Mumbai');
