-- 1. Khởi tạo bảng và nạp 1.000.000 dòng sự kiện
DROP TABLE IF EXISTS events_1m;
CREATE TABLE events_1m (
    event_id BIGSERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    event_type VARCHAR(30) NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    created_at TIMESTAMP NOT NULL
);

INSERT INTO events_1m (user_id, event_type, amount, created_at)
SELECT
    (random() * 50000)::INT + 1,
    (ARRAY['view', 'click', 'add_to_cart', 'purchase'])[((s - 1) % 4) + 1],
    ROUND((random() * 500000)::NUMERIC, 2),
    TIMESTAMP '2026-01-01' + (random() * 365) * INTERVAL '1 day'
FROM generate_series(1, 1000000) AS s;

-- Cập nhật thống kê phân phối dữ liệu cho trình tối ưu truy vấn (Query Planner)
ANALYZE events_1m;

-- 2. ĐO TRƯỚC KHI TẠO INDEX (Quan sát 'Seq Scan' và 'Execution Time')
EXPLAIN (ANALYZE, BUFFERS)
SELECT event_id, event_type, amount, created_at
FROM events_1m
WHERE user_id = 12345
  AND created_at >= TIMESTAMP '2026-06-01'
  AND created_at <  TIMESTAMP '2026-09-01';

-- 3. Tạo Composite B-Tree Index trên cặp cột (user_id, created_at)
CREATE INDEX idx_events_1m_user_created
ON events_1m (user_id, created_at);

ANALYZE events_1m;

-- 4. ĐO SAU KHI TẠO INDEX (Quan sát 'Index Scan' và thời gian giảm mạnh)
EXPLAIN (ANALYZE, BUFFERS)
SELECT event_id, event_type, amount, created_at
FROM events_1m
WHERE user_id = 12345
  AND created_at >= TIMESTAMP '2026-06-01'
  AND created_at <  TIMESTAMP '2026-09-01';
