# Dữ liệu giả lập nhận về từ API đơn hàng (JSON lồng nhau)
raw_orders = [
    {
        "order_id": "ORD-101",
        "status": "completed",
        "customer": {"id": 1, "name": "Nguyễn Văn An", "city": "Hồ Chí Minh"},
        "items": [
            {"sku": "LAP-01", "qty": 1, "price": 20000000},
            {"sku": "MOU-02", "qty": 2, "price": 500000},
        ],
    },
    {
        "order_id": "ORD-102",
        "status": "cancelled",
        "customer": {"id": 2, "name": "Trần Thị Bình", "city": "Hà Nội"},
        "items": [
            {"sku": "KEY-05", "qty": 1, "price": 1500000},
        ],
    },
    {
        "order_id": "ORD-103",
        "status": "completed",
        # Cố tình thiếu khóa 'city' để kiểm tra cơ chế đọc an toàn .get()
        "customer": {"id": 3, "name": "Lê Hoàng Cường"},
        "items": [
            {"sku": "LAP-01", "qty": 1, "price": 20000000},
            {"sku": "MON-09", "qty": 1, "price": 7500000},
        ],
    },
]

# 1. Truy xuất an toàn với .get() và làm phẳng (Flatten) danh sách đơn hàng
flattened_orders = []
for order in raw_orders:
    customer = order.get("customer", {})
    total_amount = sum(item["qty"] * item["price"] for item in order.get("items", []))
    flattened_orders.append({
        "order_id": order["order_id"],
        "customer_name": customer.get("name", "Unknown"),
        "city": customer.get("city", "Chưa cập nhật"),
        "status": order.get("status"),
        "total_amount": total_amount,
    })

print("=== 1. Dữ liệu sau khi làm phẳng ===")
for row in flattened_orders:
    print(row)

# 2. List Comprehension: Lọc mã đơn hàng 'completed' có tổng tiền > 25 triệu
high_value_ids = [
    row["order_id"]
    for row in flattened_orders
    if row["status"] == "completed" and row["total_amount"] > 25_000_000
]
print("\n=== 2. Đơn hoàn thành giá trị cao ===", high_value_ids)

# 3. Dict Comprehension: Tạo bảng tra cứu nhanh {order_id: total_amount}
order_lookup = {row["order_id"]: row["total_amount"] for row in flattened_orders}
print("\n=== 3. Bảng tra cứu nhanh ===", order_lookup)

# 4. Set Comprehension: Lấy tập hợp mã sản phẩm (SKU) duy nhất đã xuất hiện
unique_skus = {
    item["sku"]
    for order in raw_orders
    for item in order.get("items", [])
}
print("\n=== 4. Danh sách SKU duy nhất ===", unique_skus)

# =====================================================================
# BÀI TẬP TỰ LUYỆN (VIẾT CODE GIẢI BÊN DƯỚI MỖI ĐỀ BÀI)
# =====================================================================
# Bài 1: Dùng List Comprehension trích xuất danh sách tên khách hàng ('customer_name') của các đơn 'completed'.

# Bài 2: Tính tổng doanh thu thực tế (chỉ tính các đơn có status == 'completed') từ danh sách flattened_orders.

# Bài 3: Nhóm tổng doanh thu theo từng mã SKU từ raw_orders (tính cả mọi trạng thái đơn) thành một dict dạng {'LAP-01': 40000000, ...}.
