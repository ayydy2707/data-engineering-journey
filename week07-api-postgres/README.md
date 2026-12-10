# Tuần 7: Thu thập dữ liệu REST API & Nạp tự động vào PostgreSQL

## Nội dung đã hoàn thành
1. **Bảo mật cấu hình (`.env` & `.env.example`):** Quản lý thông tin kết nối PostgreSQL qua `python-dotenv`, loại trừ `.env` khỏi Git.
2. **Thu thập REST API bền bỉ (`src/01_api_pagination_retry.py`):** Tích hợp `requests.Session` với `Retry` (Exponential Backoff cho mã lỗi 429/5xx), cấu hình `timeout` và vòng lặp phân trang tự động (`limit` & `skip`).
3. **Nạp dữ liệu lũy đẳng (`src/02_api_to_postgres_upsert.py`):** Sử dụng `psycopg` thực thi batch Upsert (`INSERT ... ON CONFLICT (external_product_id) DO UPDATE`) đảm bảo chạy lại pipeline không trùng lặp dữ liệu, kết hợp `SQLAlchemy` kiểm tra thống kê sau nạp.
