import unittest

from scripts.replay_external_vs_simulated import build_replay_payload


class ExternalVsSimulatedReplayTests(unittest.TestCase):
    def test_replay_preserves_source_identity_and_prevents_false_numeric_comparison(self):
        forecast = {
            "source": "Open-Meteo Air Quality API / CAMS model forecast",
            "source_type": "forecast_model_data_not_station_measurements",
            "requested_location": {"latitude": 51.5072, "longitude": -0.1276},
            "model_grid_location": {"latitude": 51.5, "longitude": -0.1},
            "timezone": "UTC",
            "units": {"pm2_5": "ug/m3", "pm10": "ug/m3", "european_aqi": "EAQI", "us_aqi": "US AQI"},
            "hourly": [{"timestamp": "2026-12-28T00:00", "pm2_5": 10.0, "pm10": 15.0,
                        "european_aqi": 20, "us_aqi": 25}],
            "raw_response": {"fixture": "captured"},
            "raw_response_sha256": "a" * 64,
        }
        result = build_replay_payload(
            forecast, seed=7, retrieved_at_utc="2026-12-28T00:00:00+00:00"
        )
        self.assertEqual(result["external_forecast"]["raw_response"], {"fixture": "captured"})
        self.assertEqual(result["external_forecast"]["raw_response_sha256"], "a" * 64)
        self.assertEqual(result["simulated_stream"]["seed"], 7)
        self.assertEqual(result["simulated_stream"]["source_type"],
                         "synthetic_simulated_sensor_values_not_station_measurements")
        self.assertFalse(result["comparison_boundary"]["direct_numeric_comparison_allowed"])

    def test_simulated_replay_is_deterministic_for_fixed_seed_and_timestamp(self):
        forecast = {
            "source": "Open-Meteo",
            "source_type": "forecast_model_data_not_station_measurements",
            "requested_location": {},
            "model_grid_location": {},
            "timezone": "UTC",
            "units": {},
            "hourly": [{"timestamp": "2026-12-28T00:00", "pm2_5": 10.0}],
            "raw_response": {},
            "raw_response_sha256": "b" * 64,
        }
        kwargs = dict(seed=42, retrieved_at_utc="2026-12-28T00:00:00+00:00")
        a = build_replay_payload(forecast, **kwargs)
        b = build_replay_payload(forecast, **kwargs)
        self.assertEqual(a["simulated_stream"], b["simulated_stream"])


if __name__ == "__main__":
    unittest.main()
