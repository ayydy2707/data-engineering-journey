# Tuần 2: PostgreSQL & Thiết kế lược đồ CSDL Thương mại điện tử

## Nội dung đã hoàn thành
1. **Thiết kế lược đồ 3NF (`sql/01_schema.sql`):** Xây dựng 5 bảng (`categories`, `products`, `customers`, `orders`, `order_items`) với đầy đủ khóa chính, khóa ngoại, ràng buộc `CHECK`, kiểu dữ liệu `NUMERIC` và `JSONB`.
2. **Sinh dữ liệu tự động (`sql/02_seed_data.sql`):** Sử dụng `generate_series()` khởi tạo 200 khách hàng, 50 sản phẩm, 1.200 đơn hàng và 3.600 chi tiết đơn hàng.
3. **Phân tích dữ liệu nghiệp vụ (`sql/03_analytics_queries.sql`):** Giải quyết 15 bài toán thống kê doanh thu, tỷ trọng danh mục, AOV, tỷ lệ hủy đơn và cảnh báo tồn kho.
