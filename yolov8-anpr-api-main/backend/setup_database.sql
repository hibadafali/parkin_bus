-- SQL Script to create tables and seed users for Bus Parking System
-- Run this in phpMyAdmin if init_db.py fails

-- Create tables
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    role VARCHAR(20) DEFAULT 'operator',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email)
);

CREATE TABLE IF NOT EXISTS buses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    plate_number VARCHAR(20) UNIQUE NOT NULL,
    company_name VARCHAR(100),
    driver_name VARCHAR(100),
    contact_number VARCHAR(20),
    is_registered BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_plate (plate_number)
);

CREATE TABLE IF NOT EXISTS parking_slots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    slot_number VARCHAR(10) UNIQUE NOT NULL,
    is_occupied BOOLEAN DEFAULT FALSE,
    current_bus_id INT,
    FOREIGN KEY (current_bus_id) REFERENCES buses(id)
);

CREATE TABLE IF NOT EXISTS parking_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bus_id INT NOT NULL,
    slot_id INT NOT NULL,
    entry_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    exit_time DATETIME,
    fee FLOAT DEFAULT 0.0,
    status VARCHAR(20) DEFAULT 'active',
    FOREIGN KEY (bus_id) REFERENCES buses(id),
    FOREIGN KEY (slot_id) REFERENCES parking_slots(id)
);

-- Seed parking slots (A1 to A20)
INSERT IGNORE INTO parking_slots (slot_number) VALUES
('A1'), ('A2'), ('A3'), ('A4'), ('A5'),
('A6'), ('A7'), ('A8'), ('A9'), ('A10'),
('A11'), ('A12'), ('A13'), ('A14'), ('A15'),
('A16'), ('A17'), ('A18'), ('A19'), ('A20');

-- Seed users (passwords are hashed for: admin123, driver123, operator123)
INSERT IGNORE INTO users (username, email, password_hash, role) VALUES
('admin', 'admin@busparking.com', 'scrypt:32768:8:1$pVGxQzHlKqWMN8Ks$c8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0', 'admin'),
('driver1', 'driver1@busparking.com', 'scrypt:32768:8:1$pVGxQzHlKqWMN8Ks$c8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0', 'driver'),
('operator1', 'operator1@busparking.com', 'scrypt:32768:8:1$pVGxQzHlKqWMN8Ks$c8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0', 'operator');

-- Note: The password hashes above are placeholders. 
-- You'll need to run the Python script to generate proper hashes.
