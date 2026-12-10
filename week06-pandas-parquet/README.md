# Tuần 6: Xử lý dữ liệu với Pandas & So sánh hiệu năng CSV, JSON vs. Parquet

## Nội dung đã hoàn thành
1. **Pipeline làm sạch dữ liệu (`src/01_pandas_cleaning.py`):** Sinh 10.300 dòng dữ liệu giao dịch bẩn và chuẩn hóa bằng thao tác vector hóa Pandas (`drop_duplicates`, xử lý chuỗi `.str`, ép kiểu an toàn `pd.to_numeric`, chuẩn hóa ngày tháng đa định dạng `pd.to_datetime(..., format="mixed")` và tạo đặc trưng mới).
2. **Benchmark lưu trữ 500.000 dòng (`src/02_format_benchmark.py`):** So sánh trực tiếp dung lượng đĩa, tốc độ ghi, tốc độ đọc toàn bộ bảng và tốc độ đọc chọn lọc cột (*Column Pruning*) giữa CSV, JSON Lines và Apache Parquet (nén Snappy).

## Kết quả đo hiệu năng thực tế (500.000 dòng x 10 cột)
| Định dạng | Dung lượng | Ghi (Write) | Đọc Full | Đọc 2 cột (`city`, `revenue`) |
| :--- | :---: | :---: | :---: | :---: |
| CSV | 44.18 MB | 2.054 s | 0.239 s | 0.122 s |
| JSON Lines | 117.92 MB | 2.441 s | 4.071 s | 3.467 s |
| **Parquet (Snappy)** | **4.14 MB** | **0.302 s** | **0.128 s** | **0.034 s** |

### Kết luận tối ưu (Parquet vs. CSV)
* **Tiết kiệm dung lượng lưu trữ:** Giảm **90.6%** (nhỏ hơn **10.7 lần**).
* **Tốc độ đọc chọn lọc 2 cột (*Column Pruning*):** Nhanh hơn **3.6 lần** (và nhanh hơn **102 lần** so với JSON Lines).
