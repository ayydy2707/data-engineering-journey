import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.config import BRONZE_DIR, OPEN_METEO_URL, TIMEZONE_NAME, CityTarget, VIETNAM_CITIES


def create_resilient_session(total_retries: int = 4, backoff_factor: float = 1.0) -> requests.Session:
    """Khởi tạo HTTP Session tự động thử lại khi gặp lỗi mạng hoặc mã 429/5xx."""
    retry_strategy = Retry(
        total=total_retries,
        backoff_factor=backoff_factor,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session = requests.Session()
    session.headers.update({"User-Agent": "VietnamWeatherMiniETL/1.0"})
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def extract_cities_weather(
    cities: tuple[CityTarget, ...] = VIETNAM_CITIES,
    bronze_dir: Path = BRONZE_DIR,
) -> tuple[list[dict[str, Any]], Path]:
    """Gọi Open-Meteo API cho từng thành phố và lưu bản chụp dữ liệu thô ra tầng Bronze."""
    session = create_resilient_session()
    raw_bundles: list[dict[str, Any]] = []

    for idx, city in enumerate(cities):
        params = {
            "latitude": city.latitude,
            "longitude": city.longitude,
            "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            "timezone": TIMEZONE_NAME,
            "forecast_days": 3,
        }
        response = session.get(OPEN_METEO_URL, params=params, timeout=(5, 15))
        response.raise_for_status()

        raw_bundles.append({
            "city": city.name,
            "payload": response.json(),
        })

        if idx < len(cities) - 1:
            time.sleep(0.2)

    bronze_dir.mkdir(parents=True, exist_ok=True)
    run_stamp = datetime.now(ZoneInfo(TIMEZONE_NAME)).strftime("%Y%m%d_%H%M%S")
    bronze_path = bronze_dir / f"weather_raw_{run_stamp}.json"

    with bronze_path.open("w", encoding="utf-8") as f:
        json.dump(raw_bundles, f, ensure_ascii=False, indent=2)

    return raw_bundles, bronze_path
