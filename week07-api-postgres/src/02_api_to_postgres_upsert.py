import json
import os
from typing import Any
import psycopg
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from src_api_helper import fetch_and_transform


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


def upsert_products_to_postgres(records: list[dict[str, Any]]) -> int:
    """Nạp dữ liệu theo lô vào PostgreSQL bằng cơ chế Upsert (ON CONFLICT DO UPDATE)."""
    if not records:
        return 0

    upsert_sql = """
    INSERT INTO api_products_catalog (
        external_product_id,
        title,
        category,
        brand,
        price,
        rating,
        stock,
        tags,
        source_updated_at
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s)
    ON CONFLICT (external_product_id) DO UPDATE SET
        title = EXCLUDED.title,
        category = EXCLUDED.category,
        brand = EXCLUDED.brand,
        price = EXCLUDED.price,
        rating = EXCLUDED.rating,
        stock = EXCLUDED.stock,
        tags = EXCLUDED.tags,
        source_updated_at = EXCLUDED.source_updated_at,
        ingested_at = CURRENT_TIMESTAMP;
    """

    rows_to_insert = [
        (
            r["external_product_id"],
            r["title"],
            r["category"],
            r["brand"],
            r["price"],
            r["rating"],
            r["stock"],
            json.dumps(r["tags"], ensure_ascii=False),
            r["source_updated_at"],
        )
        for r in records
    ]

    conn_kwargs = get_pg_conn_kwargs()
    with psycopg.connect(**conn_kwargs) as conn:
        with conn.cursor() as cur:
            cur.executemany(upsert_sql, rows_to_insert)
        conn.commit()

    return len(rows_to_insert)


def verify_with_sqlalchemy() -> None:
    """Dùng SQLAlchemy kiểm tra số lượng bản ghi và thống kê theo danh mục."""
    cfg = get_pg_conn_kwargs()
    auth = f"{cfg['user']}:{cfg['password']}" if cfg.get("password") else cfg["user"]
    db_url = f"postgresql+psycopg://{auth}@{cfg['host']}:{cfg['port']}/{cfg['dbname']}"

    engine = create_engine(db_url)
    query = text("""
        SELECT
            category,
            COUNT(*) AS so_san_pham,
            ROUND(AVG(price), 2) AS gia_trung_binh,
            SUM(stock) AS tong_ton_kho
        FROM api_products_catalog
        GROUP BY category
        ORDER BY so_san_pham DESC
        LIMIT 8;
    """)

    with engine.connect() as conn:
        total = conn.execute(text("SELECT COUNT(*) FROM api_products_catalog;")).scalar_one()
        print(f"\n=== KIỂM TRA POSTGRESQL (Tổng số dòng hiện có: {total}) ===")
        for row in conn.execute(query):
            print(f"- {row.category:<18} | SL: {row.so_san_pham:>3} | Giá TB: ${row.gia_trung_binh:>7} | Tồn kho: {row.tong_ton_kho}")


if __name__ == "__main__":
    data = fetch_and_transform()
    affected = upsert_products_to_postgres(data)
    print(f"Đã thực thi Upsert thành công {affected} bản ghi vào bảng api_products_catalog.")
    verify_with_sqlalchemy()
