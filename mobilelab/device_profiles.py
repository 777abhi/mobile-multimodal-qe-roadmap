"""Day 4: Thermal, Battery & Network Throttling Device Profiles."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class DeviceTelemetrySample:
    frame_time_ms: float
    cpu_temp_c: float
    battery_drain_mah_per_min: float
    memory_mb: float
    network_rtt_ms: float
    packet_loss_pct: float
    retries: int = 0


@dataclass(frozen=True)
class DeviceProfileBudget:
    name: str
    max_p95_frame_ms: float
    max_jank_pct: float
    max_cpu_temp_c: float
    max_memory_mb: float
    max_retry_rate: float


PROFILES: dict[str, DeviceProfileBudget] = {
    "wifi_nominal": DeviceProfileBudget(
        name="wifi_nominal",
        max_p95_frame_ms=16.67,
        max_jank_pct=5.0,
        max_cpu_temp_c=40.0,
        max_memory_mb=320.0,
        max_retry_rate=0.05,
    ),
    "lte_commute": DeviceProfileBudget(
        name="lte_commute",
        max_p95_frame_ms=20.0,
        max_jank_pct=10.0,
        max_cpu_temp_c=42.0,
        max_memory_mb=360.0,
        max_retry_rate=0.20,
    ),
    "slow_3g_lossy": DeviceProfileBudget(
        name="slow_3g_lossy",
        max_p95_frame_ms=24.0,
        max_jank_pct=15.0,
        max_cpu_temp_c=43.0,
        max_memory_mb=380.0,
        max_retry_rate=0.35,
    ),
    "thermal_throttled": DeviceProfileBudget(
        name="thermal_throttled",
        max_p95_frame_ms=28.0,
        max_jank_pct=18.0,
        max_cpu_temp_c=45.0,
        max_memory_mb=380.0,
        max_retry_rate=0.25,
    ),
}


@dataclass(frozen=True)
class DeviceProfileResult:
    profile: str
    p95_frame_ms: float
    jank_pct: float
    peak_cpu_temp_c: float
    peak_memory_mb: float
    retry_rate: float
    passed: bool
    breaches: tuple[str, ...]


def _percentile(values: Sequence[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil((pct / 100.0) * len(ordered)) - 1))
    return round(ordered[idx], 2)


def evaluate_device_profile(
    samples: Sequence[DeviceTelemetrySample],
    budget: DeviceProfileBudget,
    jank_threshold_ms: float = 16.67,
) -> DeviceProfileResult:
    """Evaluate frame jank, thermal headroom, memory ceiling, and network retry storms."""
    if not samples:
        return DeviceProfileResult(
            profile=budget.name,
            p95_frame_ms=0.0,
            jank_pct=0.0,
            peak_cpu_temp_c=0.0,
            peak_memory_mb=0.0,
            retry_rate=0.0,
            passed=False,
            breaches=("no telemetry samples",),
        )

    frame_times = [s.frame_time_ms for s in samples]
    p95_frame_ms = _percentile(frame_times, 95.0)
    jank_frames = sum(1 for ft in frame_times if ft > jank_threshold_ms)
    jank_pct = round((jank_frames / len(samples)) * 100.0, 2)
    peak_temp = round(max(s.cpu_temp_c for s in samples), 2)
    peak_mem = round(max(s.memory_mb for s in samples), 2)
    retry_rate = round(sum(s.retries for s in samples) / len(samples), 4)

    breaches: list[str] = []
    if p95_frame_ms > budget.max_p95_frame_ms:
        breaches.append(f"p95_frame_ms {p95_frame_ms} > {budget.max_p95_frame_ms}")
    if jank_pct > budget.max_jank_pct:
        breaches.append(f"jank_pct {jank_pct}% > {budget.max_jank_pct}%")
    if peak_temp > budget.max_cpu_temp_c:
        breaches.append(f"cpu_temp_c {peak_temp}C > {budget.max_cpu_temp_c}C")
    if peak_mem > budget.max_memory_mb:
        breaches.append(f"memory_mb {peak_mem}MB > {budget.max_memory_mb}MB")
    if retry_rate > budget.max_retry_rate:
        breaches.append(f"retry_rate {retry_rate} > {budget.max_retry_rate}")

    return DeviceProfileResult(
        profile=budget.name,
        p95_frame_ms=p95_frame_ms,
        jank_pct=jank_pct,
        peak_cpu_temp_c=peak_temp,
        peak_memory_mb=peak_mem,
        retry_rate=retry_rate,
        passed=len(breaches) == 0,
        breaches=tuple(breaches),
    )
