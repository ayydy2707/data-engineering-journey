import json
import re
from pathlib import Path
from typing import Any


class DataValidator:
    """Lớp kiểm tra tính hợp lệ của bản ghi giao dịch trước khi nạp vào CSDL."""

    EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

    def __init__(self, allowed_statuses: set[str] | None = None) -> None:
        self.allowed_statuses = allowed_statuses or {"completed", "pending", "cancelled"}

    def validate_record(self, record: dict[str, Any]) -> tuple[bool, list[str]]:
        """Kiểm tra 1 bản ghi. Trả về (is_valid, danh_sach_loi)."""
        errors: list[str] = []

        # 1. Kiểm tra mã giao dịch không được rỗng
        tx_id = record.get("transaction_id")
        if not isinstance(tx_id, str) or not tx_id.strip():
            errors.append("Thiếu hoặc sai định dạng transaction_id")

        # 2. Kiểm tra định dạng email
        email = record.get("email")
        if not isinstance(email, str) or not self.EMAIL_PATTERN.match(email.strip()):
            errors.append(f"Email không hợp lệ: '{email}'")

        # 3. Kiểm tra số tiền phải là số dương (loại trừ kiểu bool vì bool là lớp con của int trong Python)
        amount = record.get("amount")
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            errors.append(f"Số tiền phải lớn hơn 0 (giá trị nhận được: {amount})")

        # 4. Kiểm tra trạng thái nằm trong tập cho phép
        status = record.get("status")
        if status not in self.allowed_statuses:
            errors.append(f"Trạng thái không hợp lệ: '{status}'")

        # 5. Kiểm tra trường bắt buộc 'city'
        city = record.get("city")
        if not isinstance(city, str) or not city.strip():
            errors.append("Trường 'city' không được để trống")

        return (len(errors) == 0, errors)

    def process_batch(self, records: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
        """Phân loại toàn bộ lô dữ liệu thành 2 nhóm: valid và invalid."""
        valid_records: list[dict[str, Any]] = []
        invalid_records: list[dict[str, Any]] = []

        for idx, record in enumerate(records, start=1):
            is_valid, errors = self.validate_record(record)
            if is_valid:
                # Chuẩn hóa khoảng trắng và chữ thường cho email trước khi lưu
                cleaned = {
                    **record,
                    "transaction_id": record["transaction_id"].strip(),
                    "email": record["email"].strip().lower(),
                    "city": record["city"].strip(),
                }
                valid_records.append(cleaned)
            else:
                invalid_records.append({
                    "row_number": idx,
                    "raw_record": record,
                    "errors": errors,
                })

        return {"valid": valid_records, "invalid": invalid_records}


def main() -> None:
    raw_batch = [
        {"transaction_id": "TX-001", "email": "An.Nguyen@Example.com", "amount": 1500000, "status": "completed", "city": "  Hồ Chí Minh "},
        {"transaction_id": "TX-002", "email": "sai-dinh-dang-email", "amount": 500000, "status": "completed", "city": "Hà Nội"},
        {"transaction_id": "TX-003", "email": "binh@example.com", "amount": -250000, "status": "pending", "city": "Đà Nẵng"},
        {"transaction_id": "", "email": "cuong@example.com", "amount": 0, "status": "unknown", "city": ""},
        {"transaction_id": "TX-005", "email": "dung@example.com", "amount": True, "status": "completed", "city": "Cần Thơ"},
        {"transaction_id": "TX-006", "email": "hoa@example.com", "amount": 3200000.5, "status": "cancelled", "city": "Hải Phòng"},
    ]

    validator = DataValidator()
    result = validator.process_batch(raw_batch)

    output_dir = Path(__file__).resolve().parent.parent / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    valid_path = output_dir / "valid_records.json"
    invalid_path = output_dir / "invalid_records.json"

    with valid_path.open("w", encoding="utf-8") as f:
        json.dump(result["valid"], f, ensure_ascii=False, indent=2)

    with invalid_path.open("w", encoding="utf-8") as f:
        json.dump(result["invalid"], f, ensure_ascii=False, indent=2)

    print(f"Tổng số bản ghi đầu vào : {len(raw_batch)}")
    print(f"Bản ghi hợp lệ (Valid)  : {len(result['valid'])} -> {valid_path}")
    print(f"Bản ghi lỗi (Invalid)   : {len(result['invalid'])} -> {invalid_path}")


if __name__ == "__main__":
    main()
