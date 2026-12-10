import csv
import math
import re
from pathlib import Path
from typing import Any


class DataValidator:
    """Lớp kiểm duyệt chất lượng dữ liệu giao dịch từ dict hoặc tệp CSV."""

    EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    REQUIRED_COLUMNS = ("transaction_id", "email", "amount", "status", "city")

    def __init__(self, allowed_statuses: set[str] | None = None) -> None:
        self.allowed_statuses = allowed_statuses or {"completed", "pending", "cancelled"}

    def _parse_positive_amount(self, raw_amount: Any) -> float | None:
        """Chuyển đổi và kiểm tra số tiền dương (hỗ trợ cả số và chuỗi từ CSV)."""
        if isinstance(raw_amount, bool) or raw_amount is None:
            return None

        try:
            value = float(str(raw_amount).strip())
        except ValueError:
            return None

        # Loại trừ NaN, Infinity và các số <= 0
        if not math.isfinite(value) or value <= 0:
            return None

        return round(value, 2)

    def validate_record(self, record: dict[str, Any]) -> tuple[bool, list[str]]:
        """Kiểm tra 1 bản ghi. Trả về (is_valid, danh_sach_loi)."""
        errors: list[str] = []

        # 1. Kiểm tra mã giao dịch
        tx_id = record.get("transaction_id")
        if not isinstance(tx_id, str) or not tx_id.strip():
            errors.append("Thiếu hoặc rỗng transaction_id")

        # 2. Kiểm tra định dạng email
        email = record.get("email")
        if not isinstance(email, str) or not self.EMAIL_PATTERN.match(email.strip()):
            errors.append(f"Email không hợp lệ: '{email}'")

        # 3. Kiểm tra số tiền dương (ép kiểu an toàn từ chuỗi CSV)
        if self._parse_positive_amount(record.get("amount")) is None:
            errors.append(f"Số tiền không hợp lệ hoặc <= 0: '{record.get('amount')}'")

        # 4. Kiểm tra trạng thái hợp lệ
        raw_status = record.get("status")
        status = raw_status.strip().lower() if isinstance(raw_status, str) else raw_status
        if status not in self.allowed_statuses:
            errors.append(f"Trạng thái không hợp lệ: '{raw_status}'")

        # 5. Kiểm tra thành phố
        city = record.get("city")
        if not isinstance(city, str) or not city.strip():
            errors.append("Trường 'city' không được để trống")

        return (len(errors) == 0, errors)

    def clean_record(self, record: dict[str, Any]) -> dict[str, Any]:
        """Chuẩn hóa định dạng các trường của một bản ghi đã hợp lệ."""
        return {
            "transaction_id": str(record["transaction_id"]).strip(),
            "email": str(record["email"]).strip().lower(),
            "amount": self._parse_positive_amount(record["amount"]),
            "status": str(record["status"]).strip().lower(),
            "city": str(record["city"]).strip(),
        }

    def process_csv(
        self,
        input_csv: Path,
        valid_csv: Path,
        error_csv: Path,
    ) -> dict[str, int]:
        """Đọc dữ liệu từ tệp CSV theo luồng, phân tách bản ghi sạch và báo cáo lỗi ra CSV."""
        valid_csv.parent.mkdir(parents=True, exist_ok=True)
        error_csv.parent.mkdir(parents=True, exist_ok=True)

        error_columns = [
            "csv_line_number",
            *self.REQUIRED_COLUMNS,
            "error_count",
            "errors",
        ]

        total_rows = 0
        valid_count = 0
        invalid_count = 0

        # encoding="utf-8-sig" tự động xử lý ký tự BOM nếu CSV được xuất từ Excel
        with (
            input_csv.open("r", encoding="utf-8-sig", newline="") as infile,
            valid_csv.open("w", encoding="utf-8", newline="") as valid_file,
            error_csv.open("w", encoding="utf-8", newline="") as error_file,
        ):
            reader = csv.DictReader(infile)

            # Kiểm tra cấu trúc cột (Schema Header Check) trước khi xử lý
            fieldnames = set(reader.fieldnames or [])
            missing_cols = [col for col in self.REQUIRED_COLUMNS if col not in fieldnames]
            if missing_cols:
                raise ValueError(f"Tệp CSV thiếu các cột bắt buộc: {missing_cols}")

            valid_writer = csv.DictWriter(valid_file, fieldnames=self.REQUIRED_COLUMNS)
            error_writer = csv.DictWriter(error_file, fieldnames=error_columns)

            valid_writer.writeheader()
            error_writer.writeheader()

            # start=2 vì dòng số 1 trong tệp CSV là dòng tiêu đề (Header)
            for line_num, row in enumerate(reader, start=2):
                total_rows += 1
                is_valid, errors = self.validate_record(row)

                if is_valid:
                    valid_writer.writerow(self.clean_record(row))
                    valid_count += 1
                else:
                    error_writer.writerow({
                        "csv_line_number": line_num,
                        "transaction_id": row.get("transaction_id", ""),
                        "email": row.get("email", ""),
                        "amount": row.get("amount", ""),
                        "status": row.get("status", ""),
                        "city": row.get("city", ""),
                        "error_count": len(errors),
                        "errors": " | ".join(errors),
                    })
                    invalid_count += 1

        return {
            "total": total_rows,
            "valid": valid_count,
            "invalid": invalid_count,
        }


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    input_path = base_dir / "data" / "raw_transactions.csv"
    valid_path = base_dir / "output" / "valid_transactions.csv"
    error_path = base_dir / "output" / "error_report.csv"

    validator = DataValidator()
    stats = validator.process_csv(
        input_csv=input_path,
        valid_csv=valid_path,
        error_csv=error_path,
    )

    print("=== KẾT QUẢ KIỂM DUYỆT TỆP CSV ===")
    print(f"Tổng số dòng dữ liệu : {stats['total']}")
    print(f"Bản ghi hợp lệ      : {stats['valid']} -> {valid_path}")
    print(f"Bản ghi lỗi         : {stats['invalid']} -> {error_path}")


if __name__ == "__main__":
    main()
