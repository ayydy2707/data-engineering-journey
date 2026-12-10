import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
SQL_DIR = BASE_DIR / "sql"
LOGS_DIR = BASE_DIR / "logs"

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
TIMEZONE_NAME = "Asia/Ho_Chi_Minh"


@dataclass(frozen=True)
class CityTarget:
    name: str
    latitude: float
    longitude: float


VIETNAM_CITIES: tuple[CityTarget, ...] = (
    CityTarget("Hà Nội", 21.0285, 105.8542),
    CityTarget("Hải Phòng", 20.8449, 106.6881),
    CityTarget("Đà Nẵng", 16.0544, 108.2022),
    CityTarget("TP. Hồ Chí Minh", 10.8231, 106.6297),
    CityTarget("Cần Thơ", 10.0452, 105.7469),
)


def get_pg_conn_kwargs() -> dict[str, Any]:
    """Đọc tham số kết nối PostgreSQL từ tệp .env."""
    load_dotenv(BASE_DIR / ".env")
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
