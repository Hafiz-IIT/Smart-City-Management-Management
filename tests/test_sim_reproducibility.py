import unittest
from dataclasses import asdict

from App.Services.sim import (
    generate_sensor_batch, predict_bin_overflow, predict_traffic_hotspots,
)


class SimulationReproducibilityTests(unittest.TestCase):
    def test_sensor_batches_are_reproducible_with_fixed_seed_and_timestamp(self):
        a = generate_sensor_batch(12, seed=42, now_ms=123456)
        b = generate_sensor_batch(12, seed=42, now_ms=123456)
        self.assertEqual([asdict(row) for row in a], [asdict(row) for row in b])
        self.assertEqual(len(a), 12)
        self.assertTrue(all(row.ts == 123456 for row in a))

    def test_prediction_stubs_are_reproducible_with_fixed_seed(self):
        self.assertEqual(predict_traffic_hotspots(5, seed=7),
                         predict_traffic_hotspots(5, seed=7))
        self.assertEqual(predict_bin_overflow(5, seed=7),
                         predict_bin_overflow(5, seed=7))

    def test_invalid_counts_seeds_and_timestamps_are_rejected(self):
        for n in (0, -1, True, 10001):
            with self.subTest(n=n), self.assertRaises(ValueError):
                generate_sensor_batch(n, seed=1, now_ms=1)
        for k in (-1, True, 1001):
            with self.subTest(k=k), self.assertRaises(ValueError):
                predict_traffic_hotspots(k, seed=1)
        with self.assertRaises(ValueError):
            generate_sensor_batch(1, seed=True, now_ms=1)
        with self.assertRaises(ValueError):
            generate_sensor_batch(1, seed=1, now_ms=-1)


if __name__ == "__main__":
    unittest.main()
