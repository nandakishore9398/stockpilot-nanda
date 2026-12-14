insert into users (name,email,password_hash,role) values 

('Nanda' , 'nanda@gmail.com' , 'hash_001','admin'),
('sathwik' , 'sathwik@gmail.com' , 'hash_002' , 'manager'),
('soumith' , 'soumith@gmail.com' , 'hash_003' , 'staff') ;


insert into suppliers (name , phone , email ) values 

('dell' , '9878652345' , 'dell@gmail.com'),
('Hp','9876543211' , 'hp@gmail.com'),
('lenovo', '9876543212' , 'lenovo@gmail.com'),
('samsung' ,'9876543213' , 'samsung@gmail.com');


INSERT INTO products (sku, name, supplier_id, unit_price, quantity, reorder_level)
VALUES
('LAP-1001', 'Dell Laptop', 1, 55000.00, 10, 5),
('MOU-1002', 'Logitech Mouse', 2, 750.00, 50, 10),
('KEY-1003', 'Mechanical Keyboard', 2, 2500.00, 20, 5),
('MON-1004', 'Samsung Monitor', 1, 12000.00, 8, 10),
('CAB-1005', 'USB-C Cable', 3, 350.00, 100, 20),
('HDP-1006', 'Headphones', 3, 1800.00, 15, 5),
('SSD-1007', 'External SSD', 1, 6500.00, 4, 5);


INSERT INTO login_otps (user_id, otp_hash, expires_at, attempts, used)
VALUES
(1, 'hashed_otp_sample_001', CURRENT_TIMESTAMP + INTERVAL '5 minutes', 0, false),
(2, 'hashed_otp_sample_002', CURRENT_TIMESTAMP + INTERVAL '5 minutes', 1, false),
(3, 'hashed_otp_sample_003', CURRENT_TIMESTAMP - INTERVAL '5 minutes', 2, true);



INSERT INTO stock_movements (product_id, quantity_change, reason, created_by)
VALUES
(1, 10, 'Initial stock entry', 1),
(2, 50, 'Initial stock entry', 1),
(3, 20, 'Initial stock entry', 2),
(4, 8, 'Initial stock entry', 2),
(5, 100, 'Initial stock entry', 1),
(6, 15, 'Initial stock entry', 3),
(7, 4, 'Initial stock entry', 1),

(1, -2, 'Customer order', 2),
(2, -5, 'Customer order', 2),
(5, -10, 'Customer order', 3),
(3, 5, 'Restocked from supplier', 1);


INSERT INTO orders (customer_name, status, total, created_by)
VALUES
('Rahul Sharma', 'completed', 112500.00, 1),
('Priya Reddy', 'completed', 6000.00, 2),
('Arjun Kumar', 'pending', 7500.00, 3),
('Sneha Patel', 'completed', 8750.00, 1),
('Vikram Singh', 'pending', 15000.00, 2);


INSERT INTO order_items (order_id, product_id, quantity, price)
VALUES
(1, 1, 2, 55000.00),
(1, 2, 3, 750.00),

(2, 3, 2, 2500.00),
(2, 6, 1, 1000.00),

-- Order 3
(3, 4, 1, 7500.00),

-- Order 4
(4, 5, 5, 350.00),
(4, 6, 1, 7000.00),

-- Order 5
(5, 7, 2, 6500.00),
(5, 2, 2, 1000.00);