USE online_shop;

-- Add wishlist table
CREATE TABLE IF NOT EXISTS wishlist (
    wishlist_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id     INT NOT NULL,
    product_id  INT NOT NULL,
    added_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_wish (user_id, product_id),
    FOREIGN KEY (user_id)    REFERENCES users(user_id)    ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- Add category column to products
ALTER TABLE products ADD COLUMN IF NOT EXISTS category VARCHAR(50) DEFAULT 'Electronics';
ALTER TABLE products ADD COLUMN IF NOT EXISTS description TEXT;
ALTER TABLE products ADD COLUMN IF NOT EXISTS rating DECIMAL(2,1) DEFAULT 4.0;
ALTER TABLE products ADD COLUMN IF NOT EXISTS review_count INT DEFAULT 0;

-- Add address/phone to users
ALTER TABLE users ADD COLUMN IF NOT EXISTS phone VARCHAR(15);
ALTER TABLE users ADD COLUMN IF NOT EXISTS address TEXT;

-- Add payment_method to orders
ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_method VARCHAR(20) DEFAULT 'card';
ALTER TABLE orders ADD COLUMN IF NOT EXISTS status VARCHAR(20) DEFAULT 'confirmed';

-- Update existing products with categories and descriptions
UPDATE products SET category='Electronics', description='High-performance laptop for work and gaming', rating=4.5, review_count=128 WHERE name LIKE '%Laptop%';
UPDATE products SET category='Electronics', description='Feature-packed smartphone with stunning camera', rating=4.3, review_count=256 WHERE name LIKE '%Phone%';
UPDATE products SET category='Audio', description='Premium wireless headphones with noise cancellation', rating=4.7, review_count=89 WHERE name LIKE '%Headphone%';
UPDATE products SET category='Wearables', description='Smart fitness tracker with health monitoring', rating=4.2, review_count=67 WHERE name LIKE '%Watch%';
UPDATE products SET category='Electronics', description='Versatile tablet for work and entertainment', rating=4.4, review_count=112 WHERE name LIKE '%Tablet%';
UPDATE products SET category='Accessories', description='Ergonomic gaming mouse with precision tracking', rating=4.6, review_count=203 WHERE name LIKE '%Mouse%';
UPDATE products SET category='Accessories', description='Mechanical keyboard with RGB backlighting', rating=4.5, review_count=178 WHERE name LIKE '%Keyboard%';
UPDATE products SET category='Electronics', description='4K display with eye-care technology', rating=4.3, review_count=95 WHERE name LIKE '%Monitor%';
