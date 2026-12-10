import os
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

import psycopg
import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

HCM_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def create_resilient_session(total_retries: int = 4, backoff_factor: float = 1.0) -> requests.Session:
    """Khởi tạo HTTP Session có cơ chế tự động thử lại (Exponential Backoff)."""
    retry_strategy = Retry(
        total=total_retries,
        backoff_factor=backoff_factor,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)

    session = requests.Session()
    session.headers.update({"User-Agent": "DataEngineeringJourney-WeatherETL/1.0"})
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_hcm_weather(latitude: float = 10.8231, longitude: float = 106.6297) -> dict[str, Any]:
    """Gọi Open-Meteo API lấy dự báo nhiệt độ và độ ẩm theo giờ tại TP. Hồ Chí Minh."""
    session = create_resilient_session()
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m",
        "timezone": "Asia/Ho_Chi_Minh",
    }

    response = session.get(OPEN_METEO_URL, params=params, timeout=(5, 15))
    response.raise_for_status()
    return response.json()


def transform_weather_hourly(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Làm phẳng các mảng song song trong 'hourly' thành danh sách bản ghi chuẩn hóa."""
    hourly = payload.get("hourly") or {}
    times: list[str] = hourly.get("time", [])
    temperatures: list[float | None] = hourly.get("temperature_2m", [])
    humidities: list[int | None] = hourly.get("relative_humidity_2m", [])

    records: list[dict[str, Any]] = []
    # strict=True đảm bảo 3 mảng có độ dài bằng nhau tuyệt đối, tránh lệch dữ liệu
    for raw_time, temp, humidity in zip(times, temperatures, humidities, strict=True):
        if temp is None or humidity is None:
            continue

        # Chuyển chuỗi ISO (vd: '2026-12-10T19:00') sang đối tượng datetime có múi giờ +07:00
        dt_aware = datetime.fromisoformat(raw_time).replace(tzinfo=HCM_TZ)
        records.append({
            "forecast_time": dt_aware,
            "temperature_c": round(float(temp), 1),
            "humidity_pct": int(humidity),
        })

    return records


def get_pg_conn_kwargs() -> dict[str, Any]:
    """Đọc cấu hình kết nối PostgreSQL từ tệp .env."""
    load_dotenv()
    kwargs: dict[str, Any] = {
        "dbname": os.getenv("DB_NAME", "ecommerce_db"),
        "user": os.getenv("DB_USER", "ayydy"),
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "5432")),
    }
    password = os.getenv("DB_PASSWORD")
    if password:
        kwargs["password"] = password
    return kwargs


def upsert_weather_to_postgres(records: list[dict[str, Any]]) -> int:
    """Nạp dữ liệu thời tiết theo cơ chế Upsert (cập nhật lại nếu đã có mốc giờ dự báo)."""
    if not records:
        return 0

    upsert_sql = """
    INSERT INTO hcm_weather_hourly (
        forecast_time,
        temperature_c,
        humidity_pct
    )
    VALUES (%s, %s, %s)
    ON CONFLICT (forecast_time) DO UPDATE SET
        temperature_c = EXCLUDED.temperature_c,
        humidity_pct = EXCLUDED.humidity_pct,
        fetched_at = CURRENT_TIMESTAMP;
    """

    rows = [
        (r["forecast_time"], r["temperature_c"], r["humidity_pct"])
        for r in records
    ]

    with psycopg.connect(**get_pg_conn_kwargs()) as conn:
        with conn.cursor() as cur:
            cur.executemany(upsert_sql, rows)
        conn.commit()

    return len(rows)


def verify_daily_summary() -> None:
    """Truy vấn thống kê nhiệt độ & độ ẩm theo từng ngày trực tiếp từ PostgreSQL."""
    summary_sql = """
    SELECT
        DATE(forecast_time AT TIME ZONE 'Asia/Ho_Chi_Minh') AS ngay,
        COUNT(*) AS so_gio,
        MIN(temperature_c) AS nhiet_do_min,
        MAX(temperature_c) AS nhiet_do_max,
        ROUND(AVG(temperature_c), 1) AS nhiet_do_tb,
        ROUND(AVG(humidity_pct), 0) AS do_am_tb
    FROM hcm_weather_hourly
    GROUP BY 1
    ORDER BY 1 ASC;
    """

    with psycopg.connect(**get_pg_conn_kwargs()) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM hcm_weather_hourly;")
            total_rows = cur.fetchone()[0]
            print(f"\n=== KIỂM TRA BẢNG hcm_weather_hourly (Tổng: {total_rows} mốc giờ) ===")

            cur.execute(summary_sql)
            for ngay, so_gio, t_min, t_max, t_avg, h_avg in cur.fetchall():
                print(
                    f"- {ngay} ({so_gio:>2}h) | Nhiệt độ: {t_min:>4}°C - {t_max:>4}°C "
                    f"(TB: {t_avg:>4}°C) | Độ ẩm TB: {h_avg:>2}%"
                )


def main() -> None:
    payload = fetch_hcm_weather()
    weather_records = transform_weather_hourly(payload)
    affected = upsert_weather_to_postgres(weather_records)
    print(f"Đã Upsert thành công {affected} mốc dự báo thời tiết theo giờ tại TP. Hồ Chí Minh.")
    verify_daily_summary()


if __name__ == "__main__":
    main()
