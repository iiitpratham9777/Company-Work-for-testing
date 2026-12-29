-- NL2SQL Analytics Agent - 20-row sample PostgreSQL database
-- Run after scripts/init_db.sql

TRUNCATE sales, products, locations, customers RESTART IDENTITY CASCADE;

INSERT INTO locations (name, region) VALUES
('Delhi', 'North'),
('Mumbai', 'West'),
('Bangalore', 'South'),
('Chennai', 'South'),
('Kolkata', 'East');

INSERT INTO products (name, category, unit_price) VALUES
('iPhone 15', 'Electronics', 65000.00),
('Laptop Pro', 'Electronics', 75000.00),
('Headphones', 'Electronics', 2500.00),
('Shirt', 'Apparel', 1200.00),
('Jeans', 'Apparel', 2200.00),
('Rice 5kg', 'Groceries', 450.00),
('Cooking Oil 1L', 'Groceries', 180.00),
('Office Chair', 'Home', 5500.00),
('Cricket Bat', 'Sports', 3200.00),
('Python Book', 'Books', 900.00);

INSERT INTO customers (name, email, phone) VALUES
('Rahul Sharma', 'rahul@example.com', '+91-9000000001'),
('Priya Singh', 'priya@example.com', '+91-9000000002'),
('Amit Kumar', 'amit@example.com', '+91-9000000003'),
('Neha Verma', 'neha@example.com', '+91-9000000004'),
('Rohit Gupta', 'rohit@example.com', '+91-9000000005'),
('Anjali Mehta', 'anjali@example.com', '+91-9000000006'),
('Vikas Yadav', 'vikas@example.com', '+91-9000000007'),
('Sneha Patel', 'sneha@example.com', '+91-9000000008'),
('Arjun Das', 'arjun@example.com', '+91-9000000009'),
('Kavita Rao', 'kavita@example.com', '+91-9000000010');

INSERT INTO sales
(sale_date, location_id, product_id, customer_id, quantity, revenue, discount)
VALUES
('2026-12-22', 1, 1, 1, 1, 65000.00, 0),
('2026-12-22', 1, 3, 2, 2, 4500.00, 10),
('2026-12-22', 2, 2, 3, 1, 67500.00, 10),
('2026-12-22', 2, 4, 4, 3, 3420.00, 5),
('2026-12-21', 3, 5, 5, 2, 3960.00, 10),
('2026-12-21', 3, 6, 6, 5, 2250.00, 0),
('2026-12-21', 4, 7, 7, 4, 648.00, 10),
('2026-12-21', 4, 8, 8, 1, 5225.00, 5),
('2026-12-20', 5, 9, 9, 2, 5440.00, 15),
('2026-12-20', 5, 10, 10, 3, 2430.00, 10),
('2026-12-20', 1, 4, 1, 5, 5700.00, 5),
('2026-12-19', 2, 6, 2, 10, 4500.00, 0),
('2026-12-19', 3, 1, 3, 1, 61750.00, 5),
('2026-12-18', 4, 2, 4, 2, 150000.00, 0),
('2026-12-18', 5, 3, 5, 4, 8500.00, 15),
('2026-12-17', 1, 5, 6, 3, 5940.00, 10),
('2026-12-17', 2, 8, 7, 2, 11000.00, 0),
('2026-12-16', 3, 9, 8, 1, 3040.00, 5),
('2026-12-16', 4, 10, 9, 5, 4050.00, 10),
('2026-12-15', 5, 7, 10, 6, 972.00, 10);

-- Verification
SELECT COUNT(*) AS total_locations FROM locations;
SELECT COUNT(*) AS total_products FROM products;
SELECT COUNT(*) AS total_customers FROM customers;
SELECT COUNT(*) AS total_sales FROM sales;

-- Useful demo query
SELECT l.name AS location, SUM(s.revenue) AS total_revenue
FROM sales s
JOIN locations l ON l.id = s.location_id
GROUP BY l.name
ORDER BY total_revenue DESC;
