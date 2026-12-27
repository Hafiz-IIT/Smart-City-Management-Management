from __future__ import annotations

import hashlib
import json
import math
from urllib.parse import urlencode
from urllib.request import Request, urlopen

DEFAULT_ENDPOINT = "https://air-quality-api.open-meteo.com/v1/air-quality"
VARIABLES = ("pm2_5", "pm10", "european_aqi", "us_aqi")


def _coordinate(name: str, value: float, low: float, high: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    value = float(value)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{name} must be finite and between {low} and {high}")
    return value


def _finite_or_none(name: str, value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} values must be numeric or null")
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} values must be finite and non-negative")
    return value


def parse_response(payload: dict, *, requested_latitude: float, requested_longitude: float) -> dict:
    if not isinstance(payload, dict) or not isinstance(payload.get("hourly"), dict):
        raise ValueError("response must contain an hourly object")
    hourly = payload["hourly"]
    times = hourly.get("time")
    if not isinstance(times, list) or not times or any(not isinstance(t, str) or not t.strip() for t in times):
        raise ValueError("hourly.time must be a non-empty list of timestamp strings")
    series = {}
    for variable in VARIABLES:
        values = hourly.get(variable)
        if not isinstance(values, list) or len(values) != len(times):
            raise ValueError(f"hourly.{variable} must align with hourly.time")
        series[variable] = [_finite_or_none(variable, value) for value in values]
    rows = []
    for i, timestamp in enumerate(times):
        rows.append({"timestamp": timestamp, **{key: values[i] for key, values in series.items()}})
    units = payload.get("hourly_units", {})
    if not isinstance(units, dict):
        raise ValueError("hourly_units must be an object")
    return {
        "source": "Open-Meteo Air Quality API / CAMS model forecast",
        "requested_location": {"latitude": requested_latitude, "longitude": requested_longitude},
        "model_grid_location": {"latitude": payload.get("latitude"), "longitude": payload.get("longitude")},
        "timezone": payload.get("timezone"),
        "units": {key: units.get(key) for key in VARIABLES},
        "hourly": rows,
        "source_type": "forecast_model_data_not_station_measurements",
    }


def fetch_air_quality(latitude: float, longitude: float, *, forecast_days: int = 1,
                      timeout: float = 15.0, endpoint: str = DEFAULT_ENDPOINT) -> dict:
    lat = _coordinate("latitude", latitude, -90.0, 90.0)
    lon = _coordinate("longitude", longitude, -180.0, 180.0)
    if isinstance(forecast_days, bool) or not isinstance(forecast_days, int) or not 1 <= forecast_days <= 7:
        raise ValueError("forecast_days must be an integer from 1 to 7")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(float(timeout)) or timeout <= 0:
        raise ValueError("timeout must be finite and positive")
    if not isinstance(endpoint, str) or not endpoint.startswith("https://"):
        raise ValueError("endpoint must be an HTTPS URL")
    query = urlencode({"latitude": lat, "longitude": lon, "hourly": ",".join(VARIABLES),
                       "forecast_days": forecast_days, "timezone": "auto"})
    request = Request(f"{endpoint}?{query}", headers={"Accept": "application/json", "User-Agent": "SmartCityTwin/0.1"})
    with urlopen(request, timeout=float(timeout)) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if isinstance(payload, dict) and payload.get("error"):
        raise RuntimeError(f"Open-Meteo API error: {payload.get('reason', 'unknown')}")
    result = parse_response(payload, requested_latitude=lat, requested_longitude=lon)
    raw_bytes = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    result["raw_response"] = payload
    result["raw_response_sha256"] = hashlib.sha256(raw_bytes).hexdigest()
    return result
