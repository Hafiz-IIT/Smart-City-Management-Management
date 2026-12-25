import random
import time
from typing import List

from App.Core.Models import SensorReading
from App.Core.Utils import latlng_to_ward

SENSOR_TYPES = ["traffic", "aqi", "waste", "noise"]


def _rng(seed: int | None):
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise ValueError("seed must be an integer or None")
    return random.Random(seed)


def _jitter(base: float, spread: float, generator) -> float:
    return base + (generator.random() - 0.5) * spread


def generate_sensor_batch(
    n: int = 24, *, seed: int | None = None, now_ms: int | None = None
) -> List[SensorReading]:
    if isinstance(n, bool) or not isinstance(n, int) or not 1 <= n <= 10000:
        raise ValueError("n must be an integer from 1 to 10000")
    if now_ms is None:
        timestamp = int(time.time() * 1000)
    else:
        if isinstance(now_ms, bool) or not isinstance(now_ms, int) or now_ms < 0:
            raise ValueError("now_ms must be a non-negative integer")
        timestamp = now_ms
    generator = _rng(seed)
    base_lat, base_lng = 22.56, 88.39
    out = []
    for i in range(n):
        lat = _jitter(base_lat, 0.12, generator)
        lng = _jitter(base_lng, 0.12, generator)
        sensor_type = SENSOR_TYPES[i % len(SENSOR_TYPES)]
        base = {"aqi": 60, "traffic": 50, "waste": 40, "noise": 30}[sensor_type]
        value = round(base + generator.random() * 40, 2)
        ward = latlng_to_ward(lat, lng)
        out.append(SensorReading(
            id=f"{sensor_type}-{i}-{timestamp}",
            type=sensor_type,
            lat=lat,
            lng=lng,
            value=value,
            ward=ward,
            ts=timestamp,
        ))
    return out


def predict_traffic_hotspots(k: int = 3, *, seed: int | None = None):
    if isinstance(k, bool) or not isinstance(k, int) or not 0 <= k <= 1000:
        raise ValueError("k must be an integer from 0 to 1000")
    generator = _rng(seed)
    return [
        dict(id=f"t-{i}", lat=22.52 + generator.random() * 0.12,
             lng=88.34 + generator.random() * 0.12,
             congestion=int(60 + generator.random() * 40))
        for i in range(k)
    ]


def predict_bin_overflow(k: int = 4, *, seed: int | None = None):
    if isinstance(k, bool) or not isinstance(k, int) or not 0 <= k <= 1000:
        raise ValueError("k must be an integer from 0 to 1000")
    generator = _rng(seed)
    return [
        dict(id=f"b-{i}", ward=generator.choice(["A", "B", "C"]),
             hours=int(3 + generator.random() * 20))
        for i in range(k)
    ]
