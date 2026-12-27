"""Record a replayable external forecast beside a deterministic simulated sensor stream."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from App.Services.open_meteo_air_quality import fetch_air_quality
from App.Services.sim import generate_sensor_batch


DEFAULT_LATITUDE = 51.5072
DEFAULT_LONGITUDE = -0.1276


def build_replay_payload(
    external_forecast: dict,
    *,
    seed: int = 2026,
    retrieved_at_utc: str | None = None,
) -> dict:
    if not isinstance(external_forecast, dict):
        raise ValueError("external_forecast must be an object")
    retrieved = retrieved_at_utc or datetime.now(timezone.utc).isoformat()
    simulated = [row.model_dump() for row in generate_sensor_batch(
        4, seed=seed, now_ms=int(datetime.fromisoformat(retrieved.replace("Z", "+00:00")).timestamp() * 1000)
    )]
    aqi_rows = [row for row in simulated if row["type"] == "aqi"]
    hourly = external_forecast.get("hourly")
    if not isinstance(hourly, list) or not hourly:
        raise ValueError("external forecast must contain hourly rows")
    return {
        "retrieved_at_utc": retrieved,
        "external_forecast": {
            "source": external_forecast.get("source"),
            "source_type": external_forecast.get("source_type"),
            "requested_location": external_forecast.get("requested_location"),
            "model_grid_location": external_forecast.get("model_grid_location"),
            "timezone": external_forecast.get("timezone"),
            "units": external_forecast.get("units"),
            "first_hour": hourly[0],
            "raw_response_sha256": external_forecast.get("raw_response_sha256"),
            "raw_response": external_forecast.get("raw_response"),
        },
        "simulated_stream": {
            "source": "App.Services.sim.generate_sensor_batch",
            "source_type": "synthetic_simulated_sensor_values_not_station_measurements",
            "seed": seed,
            "readings": simulated,
            "aqi_reading": aqi_rows[0] if aqi_rows else None,
            "interpretation": "Synthetic demonstration values; not calibrated to Open-Meteo, a physical sensor, or a common AQI scale.",
        },
        "comparison_boundary": {
            "direct_numeric_comparison_allowed": False,
            "reason": "The external values are CAMS forecast/model outputs with explicit units; simulated AQI values are generated placeholders without calibration or a declared AQI standard.",
            "permitted_use": "Display source-labelled records side by side and replay the captured external response without calling the API.",
        },
    }


def run_replay(
    *,
    latitude: float = DEFAULT_LATITUDE,
    longitude: float = DEFAULT_LONGITUDE,
    forecast_days: int = 1,
    seed: int = 2026,
    fetcher: Callable = fetch_air_quality,
) -> dict:
    retrieved = datetime.now(timezone.utc).isoformat()
    forecast = fetcher(latitude, longitude, forecast_days=forecast_days)
    return build_replay_payload(forecast, seed=seed, retrieved_at_utc=retrieved)


if __name__ == "__main__":
    result = run_replay()
    output = Path("results/external_vs_simulated_replay.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "retrieved_at_utc": result["retrieved_at_utc"],
        "external_source": result["external_forecast"]["source"],
        "external_source_type": result["external_forecast"]["source_type"],
        "external_raw_sha256": result["external_forecast"]["raw_response_sha256"],
        "simulated_source": result["simulated_stream"]["source"],
        "simulated_seed": result["simulated_stream"]["seed"],
        "direct_numeric_comparison_allowed": result["comparison_boundary"]["direct_numeric_comparison_allowed"],
    }, indent=2, sort_keys=True))
