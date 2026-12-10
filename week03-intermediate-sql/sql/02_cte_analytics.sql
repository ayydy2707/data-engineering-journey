-- =====================================================================
-- BÀI 1: Chuỗi CTE - Tìm khách hàng chi tiêu vượt mức trung bình của thành phố
-- =====================================================================
WITH customer_spend AS (
    SELECT
        c.customer_id,
        c.full_name,
        c.city,
        c.tier,
        COALESCE(SUM(o.total_amount), 0) AS tong_chi_tieu
    FROM customers c
    LEFT JOIN orders o
        ON c.customer_id = o.customer_id
       AND o.status = 'completed'
    GROUP BY c.customer_id, c.full_name, c.city, c.tier
),
city_avg AS (
    SELECT
        city,
        ROUND(AVG(tong_chi_tieu), 0) AS chi_tieu_tb_thanh_pho
    FROM customer_spend
    GROUP BY city
)
SELECT
    cs.customer_id,
    cs.full_name,
    cs.city,
    cs.tong_chi_tieu,
    ca.chi_tieu_tb_thanh_pho,
    ROUND(
        (cs.tong_chi_tieu - ca.chi_tieu_tb_thanh_pho) * 100.0 /
        NULLIF(ca.chi_tieu_tb_thanh_pho, 0),
        2
    ) AS vuot_trung_binh_phan_tram
FROM customer_spend cs
JOIN city_avg ca ON cs.city = ca.city
WHERE cs.tong_chi_tieu > ca.chi_tieu_tb_thanh_pho
ORDER BY vuot_trung_binh_phan_tram DESC
LIMIT 15;

-- =====================================================================
-- BÀI 2: Chuỗi CTE - Tỷ trọng đóng góp của từng sản phẩm trong nội bộ danh mục
-- =====================================================================
WITH product_revenue AS (
    SELECT
        cat.category_id,
        cat.category_name,
        p.product_id,
        p.product_name,
        SUM(oi.quantity * oi.unit_price) AS doanh_thu_sp
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    JOIN products p ON oi.product_id = p.product_id
    JOIN categories cat ON p.category_id = cat.category_id
    WHERE o.status = 'completed'
    GROUP BY cat.category_id, cat.category_name, p.product_id, p.product_name
),
category_revenue AS (
    SELECT
        category_id,
        SUM(doanh_thu_sp) AS tong_doanh_thu_dm
    FROM product_revenue
    GROUP BY category_id
)
SELECT
    pr.category_name,
    pr.product_name,
    pr.doanh_thu_sp,
    cr.tong_doanh_thu_dm,
    ROUND(pr.doanh_thu_sp * 100.0 / NULLIF(cr.tong_doanh_thu_dm, 0), 2) AS ty_trong_noi_bo_pct
FROM product_revenue pr
JOIN category_revenue cr ON pr.category_id = cr.category_id
ORDER BY pr.category_name ASC, ty_trong_noi_bo_pct DESC
LIMIT 20;

-- =====================================================================
-- BÀI TẬP TỰ LUYỆN (VIẾT TIẾP DƯỚI ĐÂY)
-- =====================================================================
-- Bài 3 (Tự luyện): Dùng CTE tìm các thành phố có giá trị trung bình đơn hàng (AOV) cao hơn AOV trung bình của toàn bộ hệ thống.

-- Bài 4 (Tự luyện): Dùng CTE phân nhóm khách hàng theo số đơn hoàn thành: '0 đơn' (Chưa mua), '1-2 đơn' (Khách mới), '3-5 đơn' (Thân thiết), '>5 đơn' (VIP) và đếm số lượng khách ở mỗi nhóm.
