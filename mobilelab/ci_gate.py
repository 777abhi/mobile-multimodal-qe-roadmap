"""Day 7: Parallel Device-Farm CI/CD Release Gate & Crash Symbolication."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Mapping, Sequence


@dataclass(frozen=True)
class DeviceShardResult:
    shard_id: str
    device_model: str
    os_version: str
    tests_passed: int
    tests_failed: int
    sessions_run: int
    crashes: int
    raw_crash_addresses: tuple[str, ...] = ()


@dataclass(frozen=True)
class MobileGateReport:
    decision: str  # PASS | FAIL
    grounding_accuracy: float
    gesture_lifecycle_pass: bool
    vision_loop_pass: bool
    device_profile_pass: bool
    semantic_visual_pass: bool
    offline_crdt_converged: bool
    crash_free_rate_pct: float
    total_shards: int
    symbolicated_crashes: tuple[str, ...]
    blocking_reasons: tuple[str, ...]


def symbolicate_crash_trace(
    raw_addresses: Sequence[str],
    symbol_map: Mapping[str, str],
) -> tuple[str, ...]:
    """Translate raw hex stack frames into human-readable Swift/Kotlin symbols."""
    resolved: list[str] = []
    for addr in raw_addresses:
        symbol = symbol_map.get(addr, f"UNKNOWN_SYMBOL({addr})")
        resolved.append(f"{addr} -> {symbol}")
    return tuple(resolved)


def evaluate_mobile_release_gate(
    grounding_accuracy: float,
    gesture_lifecycle_pass: bool,
    vision_loop_pass: bool,
    device_profile_pass: bool,
    semantic_visual_pass: bool,
    offline_crdt_converged: bool,
    shards: Sequence[DeviceShardResult],
    symbol_map: Mapping[str, str],
    min_grounding_accuracy: float = 0.90,
    min_crash_free_rate_pct: float = 99.5,
) -> MobileGateReport:
    """Aggregate Days 1-6 metrics and sharded device-farm results into a CI release decision."""
    total_sessions = sum(s.sessions_run for s in shards)
    total_crashes = sum(s.crashes for s in shards)
    total_failed_tests = sum(s.tests_failed for s in shards)
    crash_free_rate = (
        round(((total_sessions - total_crashes) / total_sessions) * 100.0, 3)
        if total_sessions > 0
        else 0.0
    )

    all_raw_addrs: list[str] = []
    for s in shards:
        all_raw_addrs.extend(s.raw_crash_addresses)
    symbolicated = symbolicate_crash_trace(all_raw_addrs, symbol_map)

    reasons: list[str] = []
    if grounding_accuracy < min_grounding_accuracy:
        reasons.append(f"grounding_accuracy {grounding_accuracy:.2f} < {min_grounding_accuracy:.2f}")
    if not gesture_lifecycle_pass:
        reasons.append("gesture/biometric lifecycle suite failed")
    if not vision_loop_pass:
        reasons.append("vision-action computer-use loop check failed")
    if not device_profile_pass:
        reasons.append("device thermal/network profile budget breached")
    if not semantic_visual_pass:
        reasons.append("semantic visual regression detected")
    if not offline_crdt_converged:
        reasons.append("offline CRDT sync failed to converge")
    if total_failed_tests > 0:
        reasons.append(f"{total_failed_tests} device-farm shard tests failed")
    if crash_free_rate < min_crash_free_rate_pct:
        reasons.append(f"crash_free_rate {crash_free_rate}% < {min_crash_free_rate_pct}%")

    decision = "PASS" if len(reasons) == 0 else "FAIL"
    return MobileGateReport(
        decision=decision,
        grounding_accuracy=round(grounding_accuracy, 4),
        gesture_lifecycle_pass=gesture_lifecycle_pass,
        vision_loop_pass=vision_loop_pass,
        device_profile_pass=device_profile_pass,
        semantic_visual_pass=semantic_visual_pass,
        offline_crdt_converged=offline_crdt_converged,
        crash_free_rate_pct=crash_free_rate,
        total_shards=len(shards),
        symbolicated_crashes=symbolicated,
        blocking_reasons=tuple(reasons),
    )


def write_gate_reports(report: MobileGateReport, output_dir: Path) -> tuple[Path, Path]:
    json_path = output_dir / "mobile-gate-report.json"
    md_path = output_dir / "mobile-gate-report.md"

    json_path.write_text(json.dumps(asdict(report), indent=2) + "\n", encoding="utf-8")

    md_lines = [
        "# Autonomous Mobile & Multi-Modal Agent QE — CI Release Gate Report",
        "",
        f"- **Decision**: `{report.decision}`",
        f"- **Vision Grounding Accuracy**: `{report.grounding_accuracy * 100:.1f}%`",
        f"- **Gesture & Biometric Lifecycle**: `{'PASS' if report.gesture_lifecycle_pass else 'FAIL'}`",
        f"- **Vision-Action Loop Safety**: `{'PASS' if report.vision_loop_pass else 'FAIL'}`",
        f"- **Device Thermal/Network Profile**: `{'PASS' if report.device_profile_pass else 'FAIL'}`",
        f"- **Semantic Visual Regression**: `{'PASS' if report.semantic_visual_pass else 'FAIL'}`",
        f"- **Offline CRDT Convergence**: `{'PASS' if report.offline_crdt_converged else 'FAIL'}`",
        f"- **Crash-Free Session Rate**: `{report.crash_free_rate_pct:.3f}%` across `{report.total_shards}` shards",
        "",
    ]
    if report.blocking_reasons:
        md_lines.append("## Blocking Reasons")
        for r in report.blocking_reasons:
            md_lines.append(f"- {r}")
    else:
        md_lines.append("All mobile & multi-modal quality gates passed.")

    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return json_path, md_path
