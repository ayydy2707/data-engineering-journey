# Tuần 4: SQL Nâng cao – Window Functions, Deduplication & B-Tree Index

## Nội dung đã hoàn thành
1. **Window Functions (`sql/01_window_functions.sql`):** Tính doanh thu lũy kế (`SUM() OVER`), tăng trưởng MoM (`LAG`), trung bình trượt 7 ngày (`ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`), xếp hạng nội bộ danh mục (`ROW_NUMBER`, `RANK`, `DENSE_RANK`) và khoảng cách giữa các lần mua hàng.
2. **Loại trùng dữ liệu (`sql/02_deduplication.sql`):** Xử lý bản ghi trùng lặp tại bảng Staging bằng `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ingested_at DESC)` kết hợp định danh vật lý `ctid`.
3. **Tối ưu truy vấn 1 triệu dòng (`sql/03_index_benchmark.sql`):** Đánh giá hiệu năng truy vấn trước và sau khi tạo Composite B-Tree Index `(user_id, created_at)` qua `EXPLAIN (ANALYZE, BUFFERS)`.

## Kết quả đo hiệu năng trên 1.000.000 dòng (`events_1m`)
| Trạng thái | Chiến lược quét (Scan Node) | Thời gian thực thi (`Execution Time`) |
| :--- | :--- | :--- |
| Trước khi tạo Index | `Seq Scan` / `Parallel Seq Scan` | *(Điền số ms đo được trên máy bạn)* |
| Sau khi tạo Index | `Index Scan using idx_events_1m_user_created` | *(Điền số ms đo được trên máy bạn)* |
