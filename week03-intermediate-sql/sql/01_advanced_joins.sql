-- =====================================================================
-- BÀI 1: LEFT JOIN (Anti-Join) - Sản phẩm ế trong 90 ngày gần nhất
-- =====================================================================
SELECT
    p.product_id,
    p.product_name,
    c.category_name,
    p.stock_qty
FROM products p
JOIN categories c ON p.category_id = c.category_id
LEFT JOIN (
    SELECT DISTINCT oi.product_id
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.status = 'completed'
      AND o.order_date >= (SELECT MAX(order_date) - INTERVAL '90 days' FROM orders)
) recent_sales ON p.product_id = recent_sales.product_id
WHERE recent_sales.product_id IS NULL
ORDER BY p.product_id;

-- =====================================================================
-- BÀI 2: SELF JOIN - Top 15 cặp sản phẩm hay được mua kèm nhau nhất
-- =====================================================================
SELECT
    p1.product_name AS san_pham_1,
    p2.product_name AS san_pham_2,
    COUNT(*) AS so_lan_mua_cung_don
FROM order_items oi1
JOIN order_items oi2
    ON oi1.order_id = oi2.order_id
   AND oi1.product_id < oi2.product_id
JOIN orders o ON oi1.order_id = o.order_id
JOIN products p1 ON oi1.product_id = p1.product_id
JOIN products p2 ON oi2.product_id = p2.product_id
WHERE o.status = 'completed'
GROUP BY p1.product_id, p1.product_name, p2.product_id, p2.product_name
HAVING COUNT(*) >= 2
ORDER BY so_lan_mua_cung_don DESC, san_pham_1 ASC
LIMIT 15;

-- =====================================================================
-- BÀI 3: SELF JOIN - Khách hàng đặt nhiều đơn thành công trong cùng 1 ngày
-- =====================================================================
SELECT
    o1.customer_id,
    c.full_name,
    DATE(o1.order_date) AS ngay_dat,
    o1.order_id AS don_thu_nhat,
    o2.order_id AS don_thu_hai,
    (o1.total_amount + o2.total_amount) AS tong_gia_tri_2_don
FROM orders o1
JOIN orders o2
    ON o1.customer_id = o2.customer_id
   AND DATE(o1.order_date) = DATE(o2.order_date)
   AND o1.order_id < o2.order_id
JOIN customers c ON o1.customer_id = c.customer_id
WHERE o1.status = 'completed'
  AND o2.status = 'completed'
ORDER BY tong_gia_tri_2_don DESC;

-- =====================================================================
-- BÀI TẬP TỰ LUYỆN (VIẾT TIẾP DƯỚI ĐÂY)
-- =====================================================================
-- Bài 4 (Tự luyện): Dùng LEFT JOIN liệt kê tất cả danh mục (categories) kèm tổng số lượng sản phẩm đã bán thành công (hiển thị 0 nếu danh mục chưa bán được cái nào).

-- Bài 5 (Tự luyện): Dùng SELF JOIN trên bảng customers tìm các cặp khách hàng ở cùng thành phố, cùng hạng thẻ (tier) và đăng ký tài khoản trong cùng một ngày (DATE(created_at)).
