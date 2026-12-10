-- 1. Tạo bảng Staging giả lập nhận dữ liệu thô chưa có khóa chính
DROP TABLE IF EXISTS raw_transactions_staging;
CREATE TABLE raw_transactions_staging (
    transaction_code VARCHAR(30),
    customer_id INT,
    amount NUMERIC(12, 2),
    status VARCHAR(20),
    ingested_at TIMESTAMP
);

-- 2. Chèn dữ liệu mẫu có cố tình lặp mã giao dịch TXN-001 và TXN-002 ở nhiều thời điểm khác nhau
INSERT INTO raw_transactions_staging VALUES
('TXN-001', 12, 1500000, 'pending',   '2026-12-10 08:00:00'),
('TXN-001', 12, 1500000, 'completed', '2026-12-10 08:05:00'), -- Bản mới nhất cần giữ
('TXN-002', 45, 3200000, 'completed', '2026-12-10 09:10:00'),
('TXN-002', 45, 3200000, 'completed', '2026-12-10 09:10:05'), -- Bản trùng do retry
('TXN-002', 45, 3200000, 'refunded',  '2026-12-10 10:30:00'), -- Bản mới nhất cần giữ
('TXN-003', 88, 950000,  'completed', '2026-12-10 11:00:00');

-- 3. Xem trạng thái đánh số thứ tự trước khi xóa (rn = 1 là bản mới nhất)
SELECT
    ctid,
    transaction_code,
    status,
    ingested_at,
    ROW_NUMBER() OVER (
        PARTITION BY transaction_code
        ORDER BY ingested_at DESC
    ) AS rn
FROM raw_transactions_staging
ORDER BY transaction_code, rn;

-- 4. Xóa toàn bộ các bản ghi trùng lặp (rn > 1)
WITH ranked_tx AS (
    SELECT
        ctid,
        ROW_NUMBER() OVER (
            PARTITION BY transaction_code
            ORDER BY ingested_at DESC
        ) AS rn
    FROM raw_transactions_staging
)
DELETE FROM raw_transactions_staging
WHERE ctid IN (
    SELECT ctid FROM ranked_tx WHERE rn > 1
);

-- 5. Kiểm tra lại bảng sau khi làm sạch (chỉ còn đúng 3 giao dịch duy nhất)
SELECT * FROM raw_transactions_staging ORDER BY transaction_code;
