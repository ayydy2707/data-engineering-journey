from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd

from src.config import SILVER_DIR, TIMEZONE_NAME


def flatten_raw_bundles(raw_bundles: list[dict[str, Any]]) -> pd.DataFrame:
    """Làm phẳng cấu trúc JSON mảng song song của nhiều thành phố thành DataFrame."""
    rows: list[dict[str, Any]] = []

    for bundle in raw_bundles:
        city_name = str(bundle.get("city", "")).strip()
        hourly = (bundle.get("payload") or {}).get("hourly") or {}

        times = hourly.get("time", [])
        temps = hourly.get("temperature_2m", [])
        humidities = hourly.get("relative_humidity_2m", [])
        winds = hourly.get("wind_speed_10m", [])

        if not (len(times) == len(temps) == len(humidities) == len(winds)):
            raise ValueError(f"Độ dài mảng dữ liệu giờ không khớp tại thành phố: {city_name}")

        for raw_t, temp, hum, wind in zip(times, temps, humidities, winds):
            rows.append({
                "city": city_name,
                "forecast_time": raw_t,
                "temperature_c": temp,
                "humidity_pct": hum,
                "wind_speed_kmh": wind,
            })

    if not rows:
        return pd.DataFrame(columns=["city", "forecast_time", "temperature_c", "humidity_pct", "wind_speed_kmh"])

    return pd.DataFrame(rows)


def clean_and_validate_weather(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch, khử trùng lặp và lọc bỏ các bản ghi vi phạm ngưỡng vật lý."""
    if df.empty:
        return df.copy()

    cleaned = df.copy()

    # 1. Chuẩn hóa tên thành phố
    cleaned["city"] = cleaned["city"].fillna("").astype(str).str.strip()
    cleaned = cleaned[cleaned["city"] != ""].copy()

    # 2. Chuyển đổi thời gian và gắn múi giờ Asia/Ho_Chi_Minh (+07:00)
    parsed_dt = pd.to_datetime(cleaned["forecast_time"], errors="coerce")
    cleaned = cleaned[parsed_dt.notna()].copy()
    parsed_dt = parsed_dt[parsed_dt.notna()]

    if parsed_dt.dt.tz is None:
        cleaned["forecast_time"] = parsed_dt.dt.tz_localize(TIMEZONE_NAME)
    else:
        cleaned["forecast_time"] = parsed_dt.dt.tz_convert(TIMEZONE_NAME)

    # 3. Ép kiểu số học an toàn
    cleaned["temperature_c"] = pd.to_numeric(cleaned["temperature_c"], errors="coerce")
    cleaned["humidity_pct"] = pd.to_numeric(cleaned["humidity_pct"], errors="coerce")
    cleaned["wind_speed_kmh"] = pd.to_numeric(cleaned["wind_speed_kmh"], errors="coerce")

    # 4. Loại bỏ giá trị khuyết (NaN)
    cleaned = cleaned.dropna(subset=["temperature_c", "humidity_pct", "wind_speed_kmh"]).copy()

    # 5. Cổng kiểm duyệt chất lượng (Data Quality Gate - chặn giá trị ngoài ngưỡng thực tế)
    valid_mask = (
        cleaned["temperature_c"].between(-10.0, 55.0)
        & cleaned["humidity_pct"].between(0, 100)
        & (cleaned["wind_speed_kmh"] >= 0.0)
    )
    cleaned = cleaned[valid_mask].copy()

    # 6. Khử trùng lặp theo khóa chính (city, forecast_time)
    cleaned = cleaned.drop_duplicates(subset=["city", "forecast_time"], keep="last").copy()

    # 7. Làm tròn và chuẩn hóa kiểu dữ liệu cuối cùng
    cleaned["temperature_c"] = cleaned["temperature_c"].round(1)
    cleaned["humidity_pct"] = cleaned["humidity_pct"].round(0).astype("int32")
    cleaned["wind_speed_kmh"] = cleaned["wind_speed_kmh"].round(1)

    return cleaned.sort_values(by=["city", "forecast_time"]).reset_index(drop=True)


def save_silver_parquet(df: pd.DataFrame, silver_dir: Path = SILVER_DIR) -> Path:
    """Lưu dữ liệu sạch ra định dạng cột Apache Parquet (nén Snappy)."""
    silver_dir.mkdir(parents=True, exist_ok=True)
    run_stamp = datetime.now(ZoneInfo(TIMEZONE_NAME)).strftime("%Y%m%d_%H%M%S")
    silver_path = silver_dir / f"weather_clean_{run_stamp}.parquet"
    df.to_parquet(silver_path, engine="pyarrow", compression="snappy", index=False)
    return silver_path
