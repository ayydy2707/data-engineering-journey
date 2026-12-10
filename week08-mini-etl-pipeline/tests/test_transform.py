import pandas as pd
import pytest

from src.transform import clean_and_validate_weather, flatten_raw_bundles


def test_flatten_raw_bundles_success():
    """Kiểm tra làm phẳng chính xác cấu trúc JSON đa thành phố."""
    sample = [
        {
            "city": "Hà Nội",
            "payload": {
                "hourly": {
                    "time": ["2026-12-10T08:00", "2026-12-10T09:00"],
                    "temperature_2m": [22.4, 23.1],
                    "relative_humidity_2m": [75, 72],
                    "wind_speed_10m": [8.5, 9.0],
                }
            },
        }
    ]
    df = flatten_raw_bundles(sample)
    assert len(df) == 2
    assert list(df["city"]) == ["Hà Nội", "Hà Nội"]
    assert df.loc[0, "temperature_c"] == 22.4


def test_flatten_raises_on_mismatched_array_lengths():
    """Phải báo lỗi ValueError nếu API trả về độ dài các mảng giờ lệch nhau."""
    bad_sample = [
        {
            "city": "Đà Nẵng",
            "payload": {
                "hourly": {
                    "time": ["2026-12-10T08:00", "2026-12-10T09:00"],
                    "temperature_2m": [25.0],  # Thiếu 1 phần tử
                    "relative_humidity_2m": [80, 79],
                    "wind_speed_10m": [10.0, 11.0],
                }
            },
        }
    ]
    with pytest.raises(ValueError, match="không khớp"):
        flatten_raw_bundles(bad_sample)


def test_clean_removes_out_of_range_physical_values():
    """Kiểm tra Data Quality Gate chặn nhiệt độ/độ ẩm/tốc độ gió phi thực tế."""
    raw_df = pd.DataFrame([
        {"city": "TP. Hồ Chí Minh", "forecast_time": "2026-12-10T10:00", "temperature_c": 31.5, "humidity_pct": 68, "wind_speed_kmh": 12.0},
        {"city": "TP. Hồ Chí Minh", "forecast_time": "2026-12-10T11:00", "temperature_c": 99.9, "humidity_pct": 65, "wind_speed_kmh": 10.0},   # Nhiệt độ lỗi
        {"city": "TP. Hồ Chí Minh", "forecast_time": "2026-12-10T12:00", "temperature_c": 32.0, "humidity_pct": 145, "wind_speed_kmh": 10.0},  # Độ ẩm > 100%
        {"city": "TP. Hồ Chí Minh", "forecast_time": "2026-12-10T13:00", "temperature_c": 30.0, "humidity_pct": 70, "wind_speed_kmh": -5.0},  # Gió âm
    ])
    cleaned = clean_and_validate_weather(raw_df)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["temperature_c"] == 31.5


def test_clean_deduplicates_keeping_latest_record():
    """Khi trùng (city, forecast_time), giữ lại bản ghi xuất hiện sau cùng."""
    raw_df = pd.DataFrame([
        {"city": "Cần Thơ", "forecast_time": "2026-12-10T14:00", "temperature_c": 29.0, "humidity_pct": 75, "wind_speed_kmh": 6.0},
        {"city": "Cần Thơ", "forecast_time": "2026-12-10T14:00", "temperature_c": 30.4, "humidity_pct": 71, "wind_speed_kmh": 7.5},
    ])
    cleaned = clean_and_validate_weather(raw_df)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["temperature_c"] == 30.4
    assert cleaned.iloc[0]["humidity_pct"] == 71


def test_clean_handles_missing_and_malformed_types():
    """Loại bỏ các dòng có giá trị None, chuỗi rác hoặc thời gian sai định dạng."""
    raw_df = pd.DataFrame([
        {"city": "  Hải Phòng ", "forecast_time": "2026-12-10T15:00", "temperature_c": "21.66", "humidity_pct": "80.2", "wind_speed_kmh": "14.2"},
        {"city": "Hải Phòng", "forecast_time": "invalid-time", "temperature_c": 21.0, "humidity_pct": 80, "wind_speed_kmh": 10.0},
        {"city": "Hải Phòng", "forecast_time": "2026-12-10T16:00", "temperature_c": "N/A", "humidity_pct": 80, "wind_speed_kmh": 10.0},
    ])
    cleaned = clean_and_validate_weather(raw_df)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["city"] == "Hải Phòng"
    assert cleaned.iloc[0]["temperature_c"] == 21.7
    assert cleaned.iloc[0]["humidity_pct"] == 80


def test_clean_assigns_ho_chi_minh_timezone():
    """Đảm bảo cột forecast_time luôn mang múi giờ Asia/Ho_Chi_Minh (+07:00)."""
    raw_df = pd.DataFrame([
        {"city": "Hà Nội", "forecast_time": "2026-12-10T07:00", "temperature_c": 20.0, "humidity_pct": 78, "wind_speed_kmh": 5.0},
    ])
    cleaned = clean_and_validate_weather(raw_df)
    assert str(cleaned["forecast_time"].dt.tz) == "Asia/Ho_Chi_Minh"
