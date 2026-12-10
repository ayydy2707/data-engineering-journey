-- =====================================================================
-- BÀI 1: Doanh thu lũy kế (Running Total) & Tăng trưởng MoM với LAG()
-- =====================================================================
WITH monthly_rev AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS thang,
        SUM(total_amount) AS doanh_thu
    FROM orders
    WHERE status = 'completed'
    GROUP BY 1
)
SELECT
    thang,
    doanh_thu,
    SUM(doanh_thu) OVER (
        ORDER BY thang ASC
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS doanh_thu_luy_ke,
    LAG(doanh_thu, 1) OVER (ORDER BY thang ASC) AS doanh_thu_thang_truoc,
    ROUND(
        (doanh_thu - LAG(doanh_thu, 1) OVER (ORDER BY thang ASC)) * 100.0 /
        NULLIF(LAG(doanh_thu, 1) OVER (ORDER BY thang ASC), 0),
        2
    ) AS tang_truong_mom_pct
FROM monthly_rev
ORDER BY thang ASC;

-- =====================================================================
-- BÀI 2: Trung bình trượt 7 ngày (7-Day Moving Average)
-- =====================================================================
WITH daily_rev AS (
    SELECT
        DATE(order_date) AS ngay,
        SUM(total_amount) AS doanh_thu_ngay
    FROM orders
    WHERE status = 'completed'
    GROUP BY 1
)
SELECT
    ngay,
    doanh_thu_ngay,
    ROUND(
        AVG(doanh_thu_ngay) OVER (
            ORDER BY ngay ASC
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ),
        0
    ) AS trung_binh_truot_7_ngay
FROM daily_rev
ORDER BY ngay ASC
LIMIT 25;

-- =====================================================================
-- BÀI 3: Top 3 sản phẩm doanh thu cao nhất mỗi danh mục (DENSE_RANK)
-- =====================================================================
WITH product_sales AS (
    SELECT
        c.category_name,
        p.product_name,
        SUM(oi.quantity * oi.unit_price) AS doanh_thu
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    JOIN products p ON oi.product_id = p.product_id
    JOIN categories c ON p.category_id = c.category_id
    WHERE o.status = 'completed'
    GROUP BY c.category_name, p.product_name
),
ranked_products AS (
    SELECT
        category_name,
        product_name,
        doanh_thu,
        ROW_NUMBER() OVER (PARTITION BY category_name ORDER BY doanh_thu DESC) AS row_num,
        RANK()       OVER (PARTITION BY category_name ORDER BY doanh_thu DESC) AS rnk,
        DENSE_RANK() OVER (PARTITION BY category_name ORDER BY doanh_thu DESC) AS dense_rnk
    FROM product_sales
)
SELECT *
FROM ranked_products
WHERE dense_rnk <= 3
ORDER BY category_name ASC, dense_rnk ASC;

-- =====================================================================
-- BÀI TẬP TỰ LUYỆN (VIẾT TIẾP DƯỚI ĐÂY)
-- =====================================================================
-- Bài 4 (Tự luyện): Với mỗi khách hàng, liệt kê các đơn 'completed' kèm ngày đặt của đơn liền trước (LAG) và số ngày chênh lệch giữa 2 lần mua liên tiếp.

-- Bài 5 (Tự luyện): Tìm đơn hàng đầu tiên (cũ nhất) và đơn hàng gần nhất (mới nhất) của từng khách hàng bằng ROW_NUMBER() OVER (PARTITION BY customer_id ...).

-- Bài 6 (Tự luyện): Tính tỷ trọng (%) giá trị từng đơn hàng so với tổng chi tiêu của chính khách hàng đó bằng SUM(total_amount) OVER (PARTITION BY customer_id).
