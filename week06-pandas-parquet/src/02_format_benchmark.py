import time
from pathlib import Path
import pandas as pd


def measure_time(func, *args, **kwargs):
    """Đo thời gian thực thi của một hàm tính bằng giây."""
    start = time.perf_counter()
    result = func(*args, **kwargs)
    elapsed = time.perf_counter() - start
    return result, elapsed


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    clean_csv = base_dir / "output" / "clean_orders.csv"
    bench_dir = base_dir / "output" / "benchmark"
    bench_dir.mkdir(parents=True, exist_ok=True)

    if not clean_csv.exists():
        raise FileNotFoundError("Chưa có file clean_orders.csv. Hãy chạy src/01_pandas_cleaning.py trước!")

    base_df = pd.read_csv(clean_csv, parse_dates=["order_date"])

    # Nhân bản dữ liệu lên ~500.000 dòng để đo hiệu năng ở quy mô lớn
    repeat_factor = (500_000 // len(base_df)) + 1
    big_df = pd.concat([base_df] * repeat_factor, ignore_index=True).iloc[:500_000].copy()
    big_df["order_id"] = [f"ORD-{100000 + i}" for i in range(len(big_df))]

    print(f"Đang chạy Benchmark trên tập dữ liệu: {len(big_df):,} dòng x {len(big_df.columns)} cột\n")

    csv_path = bench_dir / "orders_500k.csv"
    json_path = bench_dir / "orders_500k.jsonl"
    parquet_path = bench_dir / "orders_500k.parquet"

    # 1. Đo thời gian GHI (Write)
    _, csv_write_t = measure_time(big_df.to_csv, csv_path, index=False)
    _, json_write_t = measure_time(big_df.to_json, json_path, orient="records", lines=True, date_format="iso")
    _, pq_write_t = measure_time(big_df.to_parquet, parquet_path, engine="pyarrow", compression="snappy", index=False)

    # 2. Đo dung lượng file trên ổ đĩa (MB)
    csv_size_mb = csv_path.stat().st_size / (1024 * 1024)
    json_size_mb = json_path.stat().st_size / (1024 * 1024)
    pq_size_mb = parquet_path.stat().st_size / (1024 * 1024)

    # 3. Đo thời gian ĐỌC TOÀN BỘ (Full Read)
    _, csv_read_full_t = measure_time(pd.read_csv, csv_path, parse_dates=["order_date"])
    _, json_read_full_t = measure_time(pd.read_json, json_path, lines=True)
    _, pq_read_full_t = measure_time(pd.read_parquet, parquet_path, engine="pyarrow")

    # 4. Đo thời gian ĐỌC CHỌN LỌC 2 CỘT (Column Pruning: chỉ lấy 'city' và 'revenue')
    target_cols = ["city", "revenue"]
    _, csv_read_col_t = measure_time(pd.read_csv, csv_path, usecols=target_cols)
    # JSON Lines không hỗ trợ đọc chọn lọc từ đĩa, bắt buộc nạp hết rồi mới lọc cột
    _, json_read_col_t = measure_time(lambda p: pd.read_json(p, lines=True)[target_cols], json_path)
    _, pq_read_col_t = measure_time(pd.read_parquet, parquet_path, columns=target_cols, engine="pyarrow")

    # In bảng tổng hợp kết quả
    header = f"{'Định dạng':<18} | {'Dung lượng':<12} | {'Ghi (Write)':<12} | {'Đọc Full':<12} | {'Đọc 2 cột':<12}"
    print(header)
    print("-" * len(header))
    print(f"{'CSV':<18} | {csv_size_mb:>8.2f} MB | {csv_write_t:>9.3f} s | {csv_read_full_t:>9.3f} s | {csv_read_col_t:>9.3f} s")
    print(f"{'JSON Lines':<18} | {json_size_mb:>8.2f} MB | {json_write_t:>9.3f} s | {json_read_full_t:>9.3f} s | {json_read_col_t:>9.3f} s")
    print(f"{'Parquet (Snappy)':<18} | {pq_size_mb:>8.2f} MB | {pq_write_t:>9.3f} s | {pq_read_full_t:>9.3f} s | {pq_read_col_t:>9.3f} s")

    print("\n=== TỶ LỆ TỐI ƯU CỦA PARQUET SO VỚI CSV ===")
    print(f"- Tiết kiệm dung lượng ổ đĩa : {(1 - pq_size_mb / csv_size_mb) * 100:.1f}% (nhỏ hơn {csv_size_mb / pq_size_mb:.1f} lần)")
    print(f"- Tốc độ đọc chọn lọc 2 cột  : nhanh hơn {csv_read_col_t / pq_read_col_t:.1f} lần")


if __name__ == "__main__":
    main()
