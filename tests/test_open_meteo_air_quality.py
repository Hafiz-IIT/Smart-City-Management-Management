import json
import unittest
from unittest.mock import patch

from App.Services.open_meteo_air_quality import fetch_air_quality, parse_response


SAMPLE = {
    "latitude": 13.08, "longitude": 80.27, "timezone": "Asia/Kolkata",
    "hourly_units": {"time": "iso8601", "pm2_5": "ug/m3", "pm10": "ug/m3", "european_aqi": "EAQI", "us_aqi": "US AQI"},
    "hourly": {"time": ["2026-12-25T00:00", "2026-12-25T01:00"],
               "pm2_5": [20.1, 21.2], "pm10": [35.0, 36.5],
               "european_aqi": [42, 44], "us_aqi": [55, 58]},
}


class AirQualityAdapterTests(unittest.TestCase):
    def test_parse_response_preserves_requested_and_grid_location(self):
        result = parse_response(SAMPLE, requested_latitude=13.05, requested_longitude=80.25)
        self.assertEqual(result["source_type"], "forecast_model_data_not_station_measurements")
        self.assertEqual(result["requested_location"]["latitude"], 13.05)
        self.assertEqual(result["model_grid_location"]["latitude"], 13.08)
        self.assertEqual(len(result["hourly"]), 2)
        self.assertEqual(result["hourly"][0]["pm2_5"], 20.1)

    def test_malformed_hourly_shape_rejected(self):
        bad = json.loads(json.dumps(SAMPLE))
        bad["hourly"]["pm2_5"] = [20.0]
        with self.assertRaisesRegex(ValueError, "align"):
            parse_response(bad, requested_latitude=13, requested_longitude=80)

    def test_non_finite_and_negative_pollutant_values_rejected(self):
        for value in (float("nan"), float("inf"), -1, True, "20"):
            bad = json.loads(json.dumps(SAMPLE))
            bad["hourly"]["pm2_5"][0] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_response(bad, requested_latitude=13, requested_longitude=80)

    def test_coordinate_and_forecast_validation(self):
        for lat, lon in ((91, 0), (0, 181), (True, 80), (float("nan"), 80)):
            with self.subTest(lat=lat, lon=lon), self.assertRaises(ValueError):
                fetch_air_quality(lat, lon)
        for days in (0, 8, True, 1.5):
            with self.subTest(days=days), self.assertRaises(ValueError):
                fetch_air_quality(13, 80, forecast_days=days)

    def test_fetch_uses_https_and_parses_json_without_live_network(self):
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps(SAMPLE).encode("utf-8")
        with patch("App.Services.open_meteo_air_quality.urlopen", return_value=FakeResponse()) as mocked:
            result = fetch_air_quality(13.05, 80.25, forecast_days=2)
        self.assertEqual(result["source"], "Open-Meteo Air Quality API / CAMS model forecast")
        self.assertIn("https://air-quality-api.open-meteo.com/v1/air-quality?", mocked.call_args.args[0].full_url)
        self.assertEqual(result["raw_response"], SAMPLE)
        self.assertEqual(len(result["raw_response_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
