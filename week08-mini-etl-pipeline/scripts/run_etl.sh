#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$HOME/projects/data-engineering-journey/week08-mini-etl-pipeline"
cd "$PROJECT_DIR"

mkdir -p logs
echo "[$(date '+%Y-%m-%d %H:%M:%S')] Triggering scheduled ETL job via cron..." >> logs/cron_runner.log

# Đảm bảo dịch vụ PostgreSQL đang chạy trên WSL
if ! pg_isready -q; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] PostgreSQL chưa chạy, hãy khởi động dịch vụ trước." >> logs/cron_runner.log
    exit 1
fi

# Chạy pipeline bằng Python trực tiếp trong môi trường ảo .venv
"$PROJECT_DIR/.venv/bin/python" -m src.pipeline >> logs/cron_runner.log 2>&1
