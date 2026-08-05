from __future__ import annotations

from math import exp, pi, sin
from random import Random

from .analysis import Sample


PROFILES = {"normal", "startup", "stall", "intermittent"}


def generate(profile: str = "normal", *, duration_s: float = 3.0, sample_rate_hz: int = 200, seed: int = 5) -> list[Sample]:
    if profile not in PROFILES:
        raise ValueError(f"unknown profile: {profile}")
    random = Random(seed)
    samples: list[Sample] = []
    for index in range(round(duration_s * sample_rate_hz) + 1):
        timestamp = index / sample_rate_hz
        voltage = 24.0 + 0.12 * sin(2 * pi * 120 * timestamp) + random.uniform(-0.03, 0.03)
        current = 1.2 + 0.08 * sin(2 * pi * 30 * timestamp) + random.uniform(-0.02, 0.02)
        if profile == "startup":
            current += 7.0 * exp(-timestamp / 0.10)
            voltage -= 1.8 * exp(-timestamp / 0.08)
        elif profile == "stall" and 1.0 <= timestamp <= 1.8:
            current = 6.4 + random.uniform(-0.12, 0.12)
            voltage -= 3.2
        elif profile == "intermittent" and any(abs(timestamp - center) < 0.025 for center in (0.7, 1.4, 2.2)):
            current = 5.0 + random.uniform(-0.2, 0.2)
            voltage -= 1.0
        samples.append(Sample(timestamp, voltage, current))
    return samples

