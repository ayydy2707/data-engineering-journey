import logging
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from src.config import LOGS_DIR, TIMEZONE_NAME
from src.extract import extract_cities_weather
from src.load import init_warehouse_tables, refresh_daily_mart, upsert_fact_weather
from src.transform import clean_and_validate_weather, flatten_raw_bundles, save_silver_parquet


def setup_logger() -> logging.Logger:
    """Cấu hình ghi nhật ký đồng thời ra màn hình Console và tệp logs/etl_pipeline.log."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / "etl_pipeline.log"

    logger = logging.getLogger("weather_etl")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger


def run_pipeline() -> None:
    logger = setup_logger()
    start_ts = datetime.now(ZoneInfo(TIMEZONE_NAME))
    logger.info("=== BẮT ĐẦU CHẠY VIETNAM WEATHER MINI ETL PIPELINE ===")

    try:
        # Bước 1: Extract -> Bronze JSON
        raw_bundles, bronze_path = extract_cities_weather()
        logger.info(f"[EXTRACT] Đã tải dữ liệu {len(raw_bundles)} thành phố -> {bronze_path.name}")

        # Bước 2: Transform & Quality Gate -> Silver Parquet
        raw_df = flatten_raw_bundles(raw_bundles)
        clean_df = clean_and_validate_weather(raw_df)
        silver_path = save_silver_parquet(clean_df)
        dropped = len(raw_df) - len(clean_df)
        logger.info(
            f"[TRANSFORM] Sạch: {len(clean_df)}/{len(raw_df)} bản ghi (loại {dropped} dòng lỗi/trùng) -> {silver_path.name}"
        )

        # Bước 3: Load -> PostgreSQL Fact & Gold Data Mart
        init_warehouse_tables()
        upserted = upsert_fact_weather(clean_df)
        logger.info(f"[LOAD-FACT] Đã Upsert {upserted} bản ghi vào bảng fact_weather_hourly")

        mart_rows = refresh_daily_mart()
        logger.info(f"[LOAD-MART] Đã làm mới {len(mart_rows)} dòng báo cáo tại mart_weather_daily")

        elapsed = (datetime.now(ZoneInfo(TIMEZONE_NAME)) - start_ts).total_seconds()
        logger.info(f"=== HOÀN TẤT PIPELINE THÀNH CÔNG TRONG {elapsed:.2f}s ===")

        print("\n=== BÁO CÁO TỔNG HỢP TỪ BẢNG mart_weather_daily ===")
        for city, f_date, t_min, t_max, t_avg, diff, label in mart_rows:
            diff_str = f"{diff:+.1f}°C" if diff is not None else "N/A"
            print(
                f"- {city:<16} | {f_date} | Min: {t_min:>4}°C | Max: {t_max:>4}°C | "
                f"TB: {t_avg:>4}°C ({diff_str:>6}) | {label}"
            )

    except Exception as exc:
        logger.exception(f"[FAILED] Pipeline gặp sự cố nghiêm trọng: {exc}")
        raise


if __name__ == "__main__":
    run_pipeline()
