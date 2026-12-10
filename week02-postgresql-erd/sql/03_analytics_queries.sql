-- =====================================================================
-- PHẦN 1: 5 CÂU TRUY VẤN MẪU (CHẠY THỬ ĐỂ NẮM CÚ PHÁP)
-- =====================================================================

-- Câu 1: Thống kê tổng số đơn hàng và tổng doanh thu theo từng trạng thái đơn
SELECT status, COUNT(*) AS so_don, SUM(total_amount) AS tong_doanh_thu
FROM orders
GROUP BY status
ORDER BY tong_doanh_thu DESC;

-- Câu 2: Doanh thu thực tế (chỉ tính đơn 'completed') theo từng tháng trong năm 2026
SELECT DATE_TRUNC('month', order_date)::DATE AS thang,
       COUNT(order_id) AS so_don_thanh_cong,
       SUM(total_amount) AS doanh_thu_thang
FROM orders
WHERE status = 'completed'
GROUP BY 1
ORDER BY 1;

-- Câu 3: Top 10 khách hàng chi tiêu nhiều nhất (kèm hạng thành viên và thành phố)
SELECT c.customer_id, c.full_name, c.city, c.tier,
       COUNT(o.order_id) AS tong_don,
       SUM(o.total_amount) AS tong_chi_tieu
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE o.status = 'completed'
GROUP BY c.customer_id, c.full_name, c.city, c.tier
ORDER BY tong_chi_tieu DESC
LIMIT 10;

-- Câu 4: Doanh thu và tỷ trọng (%) đóng góp theo từng danh mục sản phẩm
SELECT cat.category_name,
       SUM(oi.quantity * oi.unit_price) AS doanh_thu_danh_muc,
       ROUND(
           SUM(oi.quantity * oi.unit_price) * 100.0 /
           SUM(SUM(oi.quantity * oi.unit_price)) OVER (), 2
       ) AS ty_trong_phan_tram
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
JOIN categories cat ON p.category_id = cat.category_id
WHERE o.status = 'completed'
GROUP BY cat.category_name
ORDER BY doanh_thu_danh_muc DESC;

-- Câu 5: Truy vấn cột JSONB - Thống kê số lượng sản phẩm theo thời hạn bảo hành
SELECT attributes->>'warranty_months' AS thang_bao_hanh,
       COUNT(*) AS so_luong_san_pham,
       ROUND(AVG(price), 0) AS gia_trung_binh
FROM products
GROUP BY 1;

-- =====================================================================
-- PHẦN 2: 10 BÀI TẬP TỰ THỰC HÀNH (HÃY VIẾT SQL DƯỚI MỖI ĐỀ BÀI)
-- =====================================================================

-- Câu 6: Tính giá trị trung bình mỗi đơn hàng hoàn thành (AOV - Average Order Value) theo từng thành phố.

-- Câu 7: Tìm Top 5 sản phẩm bán chạy nhất theo tổng số lượng (quantity) ở các đơn 'completed'.

-- Câu 8: Tìm các sản phẩm có tồn kho dưới 20 (stock_qty < 20) nhưng đã bán được hơn 50 cái (cảnh báo nhập hàng).

-- Câu 9: Thống kê tỷ lệ hủy đơn (%) của từng thành phố (Số đơn 'cancelled' / Tổng số đơn của thành phố đó).

-- Câu 10: Tính tổng doanh thu theo từng hạng khách hàng (tier) và số lượng khách hàng thực tế có phát sinh đơn trong mỗi hạng.

-- Câu 11: Liệt kê các tháng có doanh thu hoàn thành vượt mốc 1.500.000.000 VNĐ (dùng GROUP BY và HAVING).

-- Câu 12: Tìm danh sách khách hàng chưa từng có bất kỳ đơn hàng 'completed' nào (gồm cả khách chưa mua và khách chỉ có đơn hủy/chờ).

-- Câu 13: Tìm 3 đơn hàng có giá trị lớn nhất trong Quý 3/2026 (từ 01/07/2026 đến 30/09/2026).

-- Câu 14: Thống kê số lượng đơn hàng phát sinh theo từng ngày trong tuần (Thứ 2 -> Chủ nhật, gợi ý dùng EXTRACT(DOW FROM order_date)).

-- Câu 15: Tính doanh thu trung bình trên mỗi khách hàng (ARPU) theo từng nhóm hạng thẻ (Standard, Silver, Gold, Platinum).
