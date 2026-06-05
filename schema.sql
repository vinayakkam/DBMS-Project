-- ============================================
-- ShopEasy Database Schema
-- Full Multi-User Online Shopping System
-- ============================================

CREATE DATABASE IF NOT EXISTS online_shop;
USE online_shop;

-- USERS TABLE
CREATE TABLE IF NOT EXISTS users (
    user_id    INT PRIMARY KEY AUTO_INCREMENT,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(100) NOT NULL UNIQUE,
    password   VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- PRODUCTS TABLE
CREATE TABLE IF NOT EXISTS products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name       VARCHAR(100),
    price      DECIMAL(10,2),
    stock      INT,
    emoji      VARCHAR(10) DEFAULT '📦'
);

-- CART TABLE (user-specific)
CREATE TABLE IF NOT EXISTS cart (
    cart_id    INT PRIMARY KEY AUTO_INCREMENT,
    user_id    INT NOT NULL,
    product_id INT NOT NULL,
    quantity   INT,
    FOREIGN KEY (user_id)    REFERENCES users(user_id)    ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- ORDERS TABLE (user-specific)
CREATE TABLE IF NOT EXISTS orders (
    order_id     INT PRIMARY KEY AUTO_INCREMENT,
    user_id      INT NOT NULL,
    order_date   DATE,
    total_amount DECIMAL(10,2),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ORDER ITEMS TABLE
CREATE TABLE IF NOT EXISTS order_items (
    order_id   INT NOT NULL,
    product_id INT NOT NULL,
    quantity   INT,
    PRIMARY KEY (order_id, product_id),
    FOREIGN KEY (order_id)   REFERENCES orders(order_id)   ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- Add emoji column if upgrading from old schema
ALTER TABLE products ADD COLUMN IF NOT EXISTS emoji VARCHAR(10) DEFAULT '📦';

-- Sample products
INSERT IGNORE INTO products (product_id, name, price, stock, emoji) VALUES
(1, 'Laptop',      50000.00, 10, '💻'),
(2, 'Phone',       20000.00, 20, '📱'),
(3, 'Headphones',   2000.00, 50, '🎧'),
(4, 'Smart Watch',  8000.00, 15, '⌚'),
(5, 'Tablet',      25000.00, 12, '📱'),
(6, 'Gaming Mouse', 1500.00, 30, '🖱️'),
(7, 'Mechanical Keyboard', 3500.00, 25, '⌨️'),
(8, 'Monitor',     18000.00,  8, '🖥️');
