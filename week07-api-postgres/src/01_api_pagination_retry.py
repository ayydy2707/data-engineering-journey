import time
from typing import Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def create_resilient_session(total_retries: int = 4, backoff_factor: float = 1.0) -> requests.Session:
    """Khởi tạo HTTP Session có cơ chế tự động thử lại (Exponential Backoff)."""
    retry_strategy = Retry(
        total=total_retries,
        backoff_factor=backoff_factor,  # Thời gian chờ: 1s, 2s, 4s, 8s
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)

    session = requests.Session()
    session.headers.update({"User-Agent": "DataEngineeringJourney/1.0"})
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_all_products(base_url: str = "https://dummyjson.com/products", page_size: int = 30) -> list[dict[str, Any]]:
    """Thu thập toàn bộ sản phẩm qua cơ chế phân trang offset (limit & skip)."""
    session = create_resilient_session()
    all_raw_products: list[dict[str, Any]] = []
    skip = 0
    page_num = 1

    while True:
        params = {"limit": page_size, "skip": skip}
        # Luôn đặt timeout=(connect_timeout, read_timeout) để tránh treo pipeline vô hạn
        response = session.get(base_url, params=params, timeout=(5, 15))
        response.raise_for_status()

        payload = response.json()
        items = payload.get("products", [])
        total = payload.get("total", 0)

        if not items:
            break

        all_raw_products.extend(items)
        print(f"[Trang {page_num}] Đã tải {len(items)} bản ghi (tiến độ: {len(all_raw_products)}/{total})")

        skip += len(items)
        page_num += 1

        if skip >= total:
            break

        # Nghỉ ngắn giữa các request để tôn trọng Rate Limit của máy chủ API
        time.sleep(0.2)

    return all_raw_products


def transform_products(raw_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Làm phẳng cấu trúc JSON lồng nhau và chuẩn hóa kiểu dữ liệu."""
    cleaned: list[dict[str, Any]] = []
    for item in raw_items:
        meta = item.get("meta") or {}
        cleaned.append({
            "external_product_id": int(item["id"]),
            "title": str(item.get("title", "")).strip(),
            "category": str(item.get("category", "uncategorized")).strip().lower(),
            "brand": str(item.get("brand") or "Generic").strip(),
            "price": round(float(item.get("price", 0.0)), 2),
            "rating": round(float(item["rating"]), 2) if item.get("rating") is not None else None,
            "stock": int(item.get("stock", 0)),
            "tags": item.get("tags") or [],
            "source_updated_at": meta.get("updatedAt"),
        })
    return cleaned


if __name__ == "__main__":
    raw = fetch_all_products(page_size=30)
    records = transform_products(raw)
    print(f"\nTổng số bản ghi sau khi làm phẳng: {len(records)}")
    print("Bản ghi mẫu đầu tiên:", records[0])
