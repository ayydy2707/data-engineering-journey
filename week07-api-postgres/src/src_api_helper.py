import importlib.util
from pathlib import Path
from typing import Any

_module_path = Path(__file__).resolve().parent / "01_api_pagination_retry.py"
_spec = importlib.util.spec_from_file_location("api_mod", _module_path)
_api_mod = importlib.util.module_from_spec(_spec)  # type: ignore[arg-type]
_spec.loader.exec_module(_api_mod)  # type: ignore[union-attr]


def fetch_and_transform() -> list[dict[str, Any]]:
    raw = _api_mod.fetch_all_products(page_size=30)
    return _api_mod.transform_products(raw)
