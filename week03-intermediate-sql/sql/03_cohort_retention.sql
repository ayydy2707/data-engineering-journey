WITH valid_orders AS (
    -- Bước 1: Lấy danh sách (khách hàng, tháng mua hàng) duy nhất từ các đơn thành công
    SELECT DISTINCT
        customer_id,
        DATE_TRUNC('month', order_date)::DATE AS order_month
    FROM orders
    WHERE status = 'completed'
),
user_cohort AS (
    -- Bước 2: Xác định tháng đầu tiên khách hàng phát sinh đơn (Cohort Month)
    SELECT
        customer_id,
        MIN(order_month) AS cohort_month
    FROM valid_orders
    GROUP BY customer_id
),
cohort_activities AS (
    -- Bước 3: Tính chỉ số tháng hoạt động (0, 1, 2...) kể từ tháng đầu tiên
    SELECT
        uc.cohort_month,
        (
            EXTRACT(YEAR FROM AGE(vo.order_month, uc.cohort_month)) * 12 +
            EXTRACT(MONTH FROM AGE(vo.order_month, uc.cohort_month))
        )::INT AS month_index,
        COUNT(DISTINCT vo.customer_id) AS active_users
    FROM valid_orders vo
    JOIN user_cohort uc ON vo.customer_id = uc.customer_id
    GROUP BY uc.cohort_month, month_index
),
cohort_size AS (
    -- Bước 4: Lấy tổng số khách hàng ban đầu của từng nhóm Cohort (tại month_index = 0)
    SELECT
        cohort_month,
        active_users AS initial_users
    FROM cohort_activities
    WHERE month_index = 0
)
-- Bước 5: Xoay ngang (Pivot) thành ma trận tỷ lệ giữ chân (%) từ M0 đến M5
SELECT
    ca.cohort_month,
    cs.initial_users AS quy_mo_cohort,
    MAX(CASE WHEN ca.month_index = 0 THEN ROUND(ca.active_users * 100.0 / cs.initial_users, 1) END) AS m0_pct,
    MAX(CASE WHEN ca.month_index = 1 THEN ROUND(ca.active_users * 100.0 / cs.initial_users, 1) END) AS m1_pct,
    MAX(CASE WHEN ca.month_index = 2 THEN ROUND(ca.active_users * 100.0 / cs.initial_users, 1) END) AS m2_pct,
    MAX(CASE WHEN ca.month_index = 3 THEN ROUND(ca.active_users * 100.0 / cs.initial_users, 1) END) AS m3_pct,
    MAX(CASE WHEN ca.month_index = 4 THEN ROUND(ca.active_users * 100.0 / cs.initial_users, 1) END) AS m4_pct,
    MAX(CASE WHEN ca.month_index = 5 THEN ROUND(ca.active_users * 100.0 / cs.initial_users, 1) END) AS m5_pct
FROM cohort_activities ca
JOIN cohort_size cs ON ca.cohort_month = cs.cohort_month
GROUP BY ca.cohort_month, cs.initial_users
ORDER BY ca.cohort_month ASC;
