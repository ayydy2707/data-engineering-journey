-- 1. Thêm 5 danh mục sản phẩm
INSERT INTO categories (category_name, description) VALUES
('Laptop & PC', 'Máy tính xách tay, máy tính để bàn và linh kiện'),
('Điện thoại & Tablet', 'Smartphone, máy tính bảng các hãng'),
('Phụ kiện công nghệ', 'Bàn phím cơ, chuột, tai nghe, cáp sạc'),
('Thiết bị mạng', 'Router Wi-Fi, Switch, thiết bị lưu trữ NAS'),
('Màn hình đồ họa', 'Màn hình độ phân giải cao và gaming');

-- 2. Sinh 50 sản phẩm
INSERT INTO products (category_id, product_name, price, stock_qty, attributes)
SELECT
    ((s - 1) % 5) + 1,
    'Sản phẩm công nghệ #' || s,
    ROUND((500000 + (random() * 25000000))::NUMERIC, -3),
    (random() * 200)::INT,
    jsonb_build_object('warranty_months', CASE WHEN s % 2 = 0 THEN 24 ELSE 12 END, 'origin', 'Vietnam')
FROM generate_series(1, 50) AS s;

-- 3. Sinh 200 khách hàng tại 5 thành phố lớn
INSERT INTO customers (full_name, email, city, tier, created_at)
SELECT
    'Khách hàng ' || s,
    'user' || s || '@example.com',
    (ARRAY['Hồ Chí Minh', 'Hà Nội', 'Đà Nẵng', 'Cần Thơ', 'Hải Phòng'])[((s - 1) % 5) + 1],
    (ARRAY['Standard', 'Silver', 'Gold', 'Platinum'])[((s - 1) % 4) + 1],
    TIMESTAMP '2025-01-01' + (random() * 365) * INTERVAL '1 day'
FROM generate_series(1, 200) AS s;

-- 4. Sinh 1.200 đơn hàng trải đều trong năm 2026
INSERT INTO orders (customer_id, order_date, status, total_amount)
SELECT
    ((s * 7) % 200) + 1,
    TIMESTAMP '2026-01-01' + (random() * 340) * INTERVAL '1 day',
    CASE
        WHEN s % 10 = 0 THEN 'cancelled'
        WHEN s % 7 = 0 THEN 'pending'
        ELSE 'completed'
    END,
    0
FROM generate_series(1, 1200) AS s;

-- 5. Sinh 3.600 chi tiết đơn hàng (3 sản phẩm/đơn) và lấy đúng đơn giá từ bảng products
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT
    o,
    p.product_id,
    ((o + item_idx) % 3) + 1,
    p.price
FROM generate_series(1, 1200) AS o
CROSS JOIN generate_series(1, 3) AS item_idx
JOIN products p ON p.product_id = ((o * 13 + item_idx * 17) % 50) + 1
ON CONFLICT (order_id, product_id) DO NOTHING;

-- 6. Cập nhật lại tổng tiền chính xác cho từng đơn hàng
UPDATE orders o
SET total_amount = sub.calc_total
FROM (
    SELECT order_id, SUM(quantity * unit_price) AS calc_total
    FROM order_items
    GROUP BY order_id
) sub
WHERE o.order_id = sub.order_id;
