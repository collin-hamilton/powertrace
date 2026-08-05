from __future__ import annotations

from dataclasses import asdict, dataclass
from math import sqrt
from statistics import fmean
from typing import Sequence


@dataclass(frozen=True)
class Sample:
    timestamp: float
    voltage: float
    current: float


@dataclass(frozen=True)
class Metrics:
    duration_s: float
    voltage_mean_v: float
    voltage_rms_v: float
    current_mean_a: float
    current_rms_a: float
    current_peak_a: float
    current_crest_factor: float
    average_power_w: float
    energy_wh: float
    inrush_ratio: float

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


def _rms(values: Sequence[float]) -> float:
    return sqrt(fmean(value * value for value in values))


def analyze(samples: Sequence[Sample]) -> Metrics:
    if len(samples) < 2:
        raise ValueError("at least two samples are required")
    duration = samples[-1].timestamp - samples[0].timestamp
    if duration <= 0:
        raise ValueError("timestamps must increase")
    voltage = [sample.voltage for sample in samples]
    current = [sample.current for sample in samples]
    power = [sample.voltage * sample.current for sample in samples]
    dt = duration / (len(samples) - 1)
    # trapezoidal integration keeps constant signals exact and avoids adding a
    # full extra sample interval.
    watt_seconds = sum((power[index - 1] + power[index]) * 0.5 * dt for index in range(1, len(power)))
    steady_start = max(0, round(len(current) * 0.75))
    steady_rms = _rms(current[steady_start:])
    current_rms = _rms(current)
    peak = max(abs(value) for value in current)
    return Metrics(
        duration_s=duration,
        voltage_mean_v=fmean(voltage),
        voltage_rms_v=_rms(voltage),
        current_mean_a=fmean(current),
        current_rms_a=current_rms,
        current_peak_a=peak,
        current_crest_factor=peak / current_rms if current_rms else 0.0,
        average_power_w=fmean(power),
        energy_wh=watt_seconds / 3600,
        inrush_ratio=peak / steady_rms if steady_rms else 0.0,
    )


def capture_transients(
    samples: Sequence[Sample],
    *,
    threshold_a: float,
    pre_samples: int = 10,
    post_samples: int = 20,
) -> list[list[Sample]]:
    if threshold_a <= 0:
        raise ValueError("threshold must be positive")
    captures: list[list[Sample]] = []
    previous_above = False
    last_end = -1
    for index, sample in enumerate(samples):
        above = abs(sample.current) >= threshold_a
        if above and not previous_above and index > last_end:
            start = max(0, index - pre_samples)
            end = min(len(samples), index + post_samples + 1)
            # extend until the signal returns below threshold, then keep the
            # requested post-trigger evidence.
            cursor = index
            while cursor < len(samples) and abs(samples[cursor].current) >= threshold_a:
                cursor += 1
            end = min(len(samples), max(end, cursor + post_samples))
            captures.append(list(samples[start:end]))
            last_end = end - 1
        previous_above = above
    return captures


def classify(metrics: Metrics, *, nominal_voltage: float = 24.0, rated_current: float = 2.0) -> dict[str, object]:
    reasons: list[str] = []
    if metrics.current_peak_a > rated_current * 3:
        reasons.append("high peak current")
    if metrics.current_rms_a > rated_current * 1.2:
        reasons.append("sustained overcurrent")
    if metrics.voltage_mean_v < nominal_voltage * 0.9:
        reasons.append("voltage sag")
    status = "alarm" if "sustained overcurrent" in reasons else "warning" if reasons else "normal"
    return {"status": status, "reasons": reasons}

