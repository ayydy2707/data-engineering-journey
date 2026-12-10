from pathlib import Path
import numpy as np
import pandas as pd


def generate_dirty_dataset(output_path: Path, n_rows: int = 10_000) -> None:
    """Sinh tệp CSV chứa dữ liệu giao dịch bẩn với nhiều dạng lỗi thực tế."""
    rng = np.random.default_rng(42)

    cities = ["  Hồ Chí Minh ", "hà nội", "Đà Nẵng", "Cần Thơ", "Hải Phòng", None]
    categories = ["Laptop & PC", "Điện thoại", "Phụ kiện", "Thiết bị mạng", "Màn hình"]
    statuses = ["completed", "COMPLETED", "pending", "cancelled", "unknown", None]

    # Tạo dữ liệu cơ sở
    df = pd.DataFrame({
        "order_id": [f"ORD-{10000 + i}" for i in range(n_rows)],
        "customer_id": rng.integers(1, 501, size=n_rows),
        "city": rng.choice(cities, size=n_rows, p=[0.30, 0.25, 0.15, 0.12, 0.13, 0.05]),
        "category": rng.choice(categories, size=n_rows),
        "quantity": rng.choice([1, 2, 3, 4, -1, 0, None], size=n_rows, p=[0.45, 0.25, 0.15, 0.08, 0.02, 0.02, 0.03]),
        "unit_price": rng.choice([500000, 1500000, 7500000, 22000000, "N/A", -50000], size=n_rows, p=[0.3, 0.3, 0.2, 0.15, 0.03, 0.02]),
        "status": rng.choice(statuses, size=n_rows, p=[0.60, 0.10, 0.12, 0.10, 0.04, 0.04]),
        "order_date": rng.choice(
            ["2026-03-15", "2026/06/20", "15-08-2026", "2026-11-05", "invalid_date", None],
            size=n_rows,
            p=[0.30, 0.25, 0.25, 0.14, 0.03, 0.03],
        ),
    })

    # Cố tình nhân bản 300 dòng đầu để tạo dữ liệu trùng lặp
    duplicates = df.iloc[:300].copy()
    dirty_df = pd.concat([df, duplicates], ignore_index=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    dirty_df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"[1] Đã sinh dữ liệu thô: {len(dirty_df):,} dòng -> {output_path}")


def clean_orders_pipeline(input_path: Path, clean_output_path: Path) -> pd.DataFrame:
    """Pipeline làm sạch và chuẩn hóa dữ liệu bằng thao tác vector hóa Pandas."""
    df = pd.read_csv(input_path, dtype=str)
    initial_count = len(df)

    # 1. Loại bỏ bản ghi trùng lặp theo khóa nghiệp vụ order_id (giữ bản đầu tiên)
    df = df.drop_duplicates(subset=["order_id"], keep="first").copy()

    # 2. Chuẩn hóa chuỗi văn bản (cắt khoảng trắng, đồng nhất chữ hoa/thường)
    df["city"] = df["city"].fillna("Chưa xác định").str.strip().str.title()
    df["category"] = df["category"].fillna("Khác").str.strip()
    df["status"] = df["status"].fillna("unknown").str.strip().str.lower()

    # 3. Lọc chỉ giữ lại các trạng thái nghiệp vụ hợp lệ
    valid_statuses = {"completed", "pending", "cancelled"}
    df = df[df["status"].isin(valid_statuses)].copy()

    # 4. Ép kiểu số học an toàn (chuỗi lỗi như 'N/A' tự động chuyển thành NaN)
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

    # 5. Chuyển đổi cột ngày tháng hỗ trợ đa định dạng (mixed formats)
    df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", dayfirst=True, errors="coerce")

    # 6. Loại bỏ các dòng thiếu thông tin cốt lõi hoặc có số lượng/đơn giá <= 0
    df = df.dropna(subset=["order_id", "customer_id", "quantity", "unit_price", "order_date"])
    df = df[(df["quantity"] > 0) & (df["unit_price"] > 0)].copy()

    # 7. Ép kiểu nguyên gọn nhẹ và tạo cột tính toán mới (Feature Engineering)
    df["customer_id"] = df["customer_id"].astype("int32")
    df["quantity"] = df["quantity"].astype("int32")
    df["unit_price"] = df["unit_price"].astype("float64")
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)

    clean_output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(clean_output_path, index=False, encoding="utf-8")

    print(f"[2] Hoàn tất làm sạch: {initial_count:,} dòng thô -> {len(df):,} dòng sạch (đã loại {initial_count - len(df):,} dòng lỗi/trùng)")
    return df


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    raw_csv = base_dir / "data" / "dirty_orders.csv"
    clean_csv = base_dir / "output" / "clean_orders.csv"

    generate_dirty_dataset(raw_csv, n_rows=10_000)
    clean_df = clean_orders_pipeline(raw_csv, clean_csv)

    print("\n=== 5 DÒNG DỮ LIỆU SAU KHI LÀM SẠCH ===")
    print(clean_df.head())
    print("\n=== KIỂU DỮ LIỆU CÁC CỘT ===")
    print(clean_df.dtypes)

    # =====================================================================
    # BÀI TẬP TỰ LUYỆN (VIẾT CODE GIẢI BÊN DƯỚI MỖI ĐỀ BÀI)
    # =====================================================================
    # Bài 1: Lọc các đơn có status == 'completed' từ clean_df, tính tổng doanh thu ('revenue') và số lượng đơn theo từng thành phố ('city'), sắp xếp giảm dần theo doanh thu.

    # Bài 2: Tìm Top 3 danh mục ('category') có giá trị trung bình mỗi đơn hàng (AOV) cao nhất ở các đơn 'completed'.

    # Bài 3: Thống kê doanh thu thực tế ('completed') theo từng tháng ('order_month') và tính thêm cột 'mom_growth_pct' (% tăng trưởng so với tháng trước bằng .pct_change()).


if __name__ == "__main__":
    main()
