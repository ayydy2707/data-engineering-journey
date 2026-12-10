from pathlib import Path
import pandas as pd
import psycopg

from src.config import SQL_DIR, get_pg_conn_kwargs


def init_warehouse_tables() -> None:
    """Đảm bảo các bảng Fact và Mart đã được khởi tạo trước khi nạp."""
    init_sql = (SQL_DIR / "01_init_warehouse.sql").read_text(encoding="utf-8")
    with psycopg.connect(**get_pg_conn_kwargs()) as conn:
        with conn.cursor() as cur:
            cur.execute(init_sql)
        conn.commit()


def upsert_fact_weather(df: pd.DataFrame) -> int:
    """Nạp dữ liệu sạch vào bảng fact_weather_hourly theo cơ chế Upsert lũy đẳng."""
    if df.empty:
        return 0

    upsert_sql = """
    INSERT INTO fact_weather_hourly (
        city,
        forecast_time,
        temperature_c,
        humidity_pct,
        wind_speed_kmh
    )
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (city, forecast_time) DO UPDATE SET
        temperature_c = EXCLUDED.temperature_c,
        humidity_pct = EXCLUDED.humidity_pct,
        wind_speed_kmh = EXCLUDED.wind_speed_kmh,
        ingested_at = CURRENT_TIMESTAMP;
    """

    rows = [
        (
            row.city,
            row.forecast_time.to_pydatetime(),
            float(row.temperature_c),
            int(row.humidity_pct),
            float(row.wind_speed_kmh),
        )
        for row in df.itertuples(index=False)
    ]

    with psycopg.connect(**get_pg_conn_kwargs()) as conn:
        with conn.cursor() as cur:
            cur.executemany(upsert_sql, rows)
        conn.commit()

    return len(rows)


def refresh_daily_mart(sql_path: Path = SQL_DIR / "02_refresh_daily_mart.sql") -> list[tuple]:
    """Chạy SQL tổng hợp cập nhật mart_weather_daily và trả về bản tóm tắt theo thành phố."""
    refresh_sql = sql_path.read_text(encoding="utf-8")
    summary_sql = """
    SELECT
        city,
        forecast_date,
        min_temp_c,
        max_temp_c,
        avg_temp_c,
        temp_diff_prev_day_c,
        weather_label
    FROM mart_weather_daily
    ORDER BY city ASC, forecast_date ASC;
    """

    with psycopg.connect(**get_pg_conn_kwargs()) as conn:
        with conn.cursor() as cur:
            cur.execute(refresh_sql)
            cur.execute(summary_sql)
            results = cur.fetchall()
        conn.commit()

    return results
