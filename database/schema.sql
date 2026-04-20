-- Dog-Cat API Platform Database Schema
-- Run: mysql -u root -p < database/schema.sql

CREATE DATABASE IF NOT EXISTS dogcat_api CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE dogcat_api;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') DEFAULT 'user',
    credits FLOAT DEFAULT 0.0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT UTC_TIMESTAMP()
);

-- API Keys table
CREATE TABLE IF NOT EXISTS api_keys (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    key_name VARCHAR(100) NOT NULL,
    key_hash VARCHAR(255) NOT NULL UNIQUE,
    key_prefix VARCHAR(15) NOT NULL,
    rate_limit_per_day INT DEFAULT 100,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT UTC_TIMESTAMP(),
    last_used_at DATETIME NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Usage Logs table
CREATE TABLE IF NOT EXISTS usage_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    api_key_id INT NOT NULL,
    timestamp DATETIME DEFAULT UTC_TIMESTAMP(),
    prediction VARCHAR(20),
    confidence FLOAT,
    tokens_used INT,
    credits_deducted FLOAT DEFAULT 1.0,
    response_time_ms INT,
    image_size_bytes INT,
    status ENUM('success', 'failed') DEFAULT 'success',
    error_message TEXT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (api_key_id) REFERENCES api_keys(id) ON DELETE CASCADE
);

-- Credit Transactions table
CREATE TABLE IF NOT EXISTS credit_transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    amount FLOAT NOT NULL,
    transaction_type ENUM('topup', 'deduction') NOT NULL,
    description VARCHAR(255),
    performed_by_admin_id INT NULL,
    created_at DATETIME DEFAULT UTC_TIMESTAMP(),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (performed_by_admin_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Default admin user (password: admin123 - CHANGE THIS!)
-- Password hash for 'admin123' using bcrypt
INSERT IGNORE INTO users (name, email, password_hash, role, credits, is_active)
VALUES (
    'Admin',
    'admin@example.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4oBeqRPBsS',
    'admin',
    999999.0,
    TRUE
);
