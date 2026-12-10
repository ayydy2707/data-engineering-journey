# Tuần 6: Xử lý dữ liệu với Pandas & So sánh hiệu năng CSV, JSON vs. Parquet

## Nội dung đã hoàn thành
1. **Pipeline làm sạch dữ liệu (`src/01_pandas_cleaning.py`):** Sinh 10.300 dòng dữ liệu giao dịch bẩn và chuẩn hóa bằng thao tác vector hóa Pandas (`drop_duplicates`, xử lý chuỗi `.str`, ép kiểu an toàn `pd.to_numeric`, chuẩn hóa ngày tháng đa định dạng `pd.to_datetime(..., format="mixed")` và tạo đặc trưng mới).
2. **Benchmark lưu trữ 500.000 dòng (`src/02_format_benchmark.py`):** So sánh trực tiếp dung lượng đĩa, tốc độ ghi, tốc độ đọc toàn bộ bảng và tốc độ đọc chọn lọc cột (*Column Pruning*) giữa CSV, JSON Lines và Apache Parquet (nén Snappy).

## Kết quả đo hiệu năng thực tế (500.000 dòng)
| Định dạng | Dung lượng | Ghi (Write) | Đọc Full | Đọc 2 cột (`city`, `revenue`) |
| :--- | :--- | :--- | :--- | :--- |
| CSV | *(Điền MB)* | *(Điền s)* | *(Điền s)* | *(Điền s)* |
| JSON Lines | *(Điền MB)* | *(Điền s)* | *(Điền s)* | *(Điền s)* |
| Parquet (Snappy) | *(Điền MB)* | *(Điền s)* | *(Điền s)* | *(Điền s)* |
