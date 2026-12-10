#!/usr/bin/env bash
set -euo pipefail

# Xác định đường dẫn tuyệt đối của thư mục week01-linux-git
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA_DIR="$PROJECT_DIR/data"
BACKUP_DIR="$PROJECT_DIR/backups"
LOG_FILE="$PROJECT_DIR/logs/backup.log"

# Tạo tên file nén kèm ngày giờ (Ví dụ: data_backup_20261210_165500.tar.gz)
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
ARCHIVE_NAME="data_backup_${TIMESTAMP}.tar.gz"

mkdir -p "$BACKUP_DIR" "$PROJECT_DIR/logs"

echo "[$(date +"%Y-%m-%d %H:%M:%S")] Bắt đầu tiến trình sao lưu dữ liệu..." | tee -a "$LOG_FILE"

# Kiểm tra thư mục data có tồn tại và có chứa file hay không
if [ -d "$DATA_DIR" ] && [ "$(ls -A "$DATA_DIR")" ]; then
    tar -czf "$BACKUP_DIR/$ARCHIVE_NAME" -C "$PROJECT_DIR" data
    FILE_SIZE=$(du -h "$BACKUP_DIR/$ARCHIVE_NAME" | cut -f1)
    echo "[$(date +"%Y-%m-%d %H:%M:%S")] Thành công: Đã tạo $ARCHIVE_NAME (Dung lượng: $FILE_SIZE)" | tee -a "$LOG_FILE"
else
    echo "[$(date +"%Y-%m-%d %H:%M:%S")] Lỗi: Thư mục data trống hoặc không tồn tại." | tee -a "$LOG_FILE"
    exit 1
fi
