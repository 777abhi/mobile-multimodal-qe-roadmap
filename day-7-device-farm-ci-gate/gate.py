#!/usr/bin/env python3
"""Day 7 master CI release gate runner for Autonomous Mobile & Multi-Modal Agent QE."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mobilelab.ci_gate import DeviceShardResult, evaluate_mobile_release_gate, write_gate_reports
from mobilelab.device_profiles import PROFILES, DeviceTelemetrySample, evaluate_device_profile
from mobilelab.gestures import BiometricInterrupt, GestureEvent, evaluate_gesture_and_lifecycle
from mobilelab.grounding import BoundingBox, batch_grounding_accuracy, evaluate_grounding
from mobilelab.offline_sync import SyncMutation, verify_crdt_convergence
from mobilelab.vision_loop import AgentAction, ScreenState, evaluate_vision_action_loop
from mobilelab.visual_regression import LayoutElement, diff_semantic_layout


def main() -> int:
    # Day 1: Vision Grounding
    grounding_results = [
        evaluate_grounding("Pay Now CTA", BoundingBox(26, 681, 338, 50), BoundingBox(24, 680, 342, 52), 0.96),
        evaluate_grounding("Search Bar", BoundingBox(16, 60, 358, 44), BoundingBox(16, 60, 358, 44), 0.98),
        evaluate_grounding("Cart Icon", BoundingBox(332, 54, 44, 44), BoundingBox(330, 52, 46, 46), 0.93),
    ]
    grounding_acc = batch_grounding_accuracy(grounding_results)

    # Day 2: Gestures & Biometrics
    gesture_res = evaluate_gesture_and_lifecycle(
        [
            GestureEvent("tap", 48, 48, 80, platform="ios"),
            GestureEvent("swipe", 300, 60, 210, velocity_pt_per_s=920.0, platform="android"),
        ],
        [
            BiometricInterrupt("face_id_fail_fallback_pin", pin_fallback_available=True),
            BiometricInterrupt("app_background_resume", background_duration_s=35.0),
        ],
    )

    # Day 3: Vision-Action Loop
    loop_res = evaluate_vision_action_loop(
        [
            AgentAction(1, "tap", "Checkout", ScreenState("cart", "h1", modal_overlay="Allow Location?")),
            AgentAction(2, "dismiss_modal", "Allow", ScreenState("payment", "h2")),
            AgentAction(3, "tap", "Place Order", ScreenState("order_confirmed", "h3")),
            AgentAction(4, "done", "Verify", ScreenState("order_confirmed", "h3")),
        ],
        goal_screen_id="order_confirmed",
    )

    # Day 4: Device Telemetry Profile
    profile_res = evaluate_device_profile(
        [
            DeviceTelemetrySample(12.2, 35.4, 4.1, 212.0, 29.0, 0.0, retries=0),
            DeviceTelemetrySample(14.5, 36.1, 4.3, 218.0, 32.0, 0.0, retries=0),
            DeviceTelemetrySample(15.8, 36.5, 4.4, 221.0, 34.0, 0.1, retries=0),
        ],
        PROFILES["wifi_nominal"],
    )

    # Day 5: Semantic Visual Regression
    visual_res = diff_semantic_layout(
        [
            LayoutElement("clock", "text", "09:41", BoundingBox(20, 12, 60, 20), 8.0),
            LayoutElement("cta_pay", "button", "Pay Now", BoundingBox(20, 740, 350, 52), 7.5, critical=True),
        ],
        [
            LayoutElement("clock", "text", "09:42", BoundingBox(20, 12, 60, 20), 8.0),
            LayoutElement("cta_pay", "button", "Pay Now", BoundingBox(20, 740, 350, 52), 7.5, critical=True),
        ],
        dynamic_ids={"clock"},
    )

    # Day 6: Offline CRDT Convergence
    sync_res = verify_crdt_convergence(
        [SyncMutation("a1", "cart-1", "qty", 2, hlc_ts=100, device_id="ios-a")],
        [SyncMutation("b1", "cart-1", "shipping", "express", hlc_ts=105, device_id="android-b")],
    )

    # Day 7: Device Farm Shards
    shards = [
        DeviceShardResult("shard-ios-15pro", "iPhone 15 Pro", "iOS 18.2", 42, 0, 600, 1),
        DeviceShardResult("shard-pixel-8", "Pixel 8", "Android 15", 42, 0, 600, 0),
        DeviceShardResult("shard-ios-se3", "iPhone SE 3", "iOS 17.6", 38, 0, 400, 1),
    ]

    report = evaluate_mobile_release_gate(
        grounding_accuracy=grounding_acc,
        gesture_lifecycle_pass=bool(gesture_res["passed"]),
        vision_loop_pass=loop_res.passed,
        device_profile_pass=profile_res.passed,
        semantic_visual_pass=visual_res.passed,
        offline_crdt_converged=bool(sync_res["converged"]),
        shards=shards,
        symbol_map={},
    )

    json_path, md_path = write_gate_reports(report, ROOT)
    print(f"[MOBILE-GATE] Decision: {report.decision} (Crash-free: {report.crash_free_rate_pct:.3f}%)")
    print(f"[MOBILE-GATE] Reports written to {json_path.name} and {md_path.name}")
    return 0 if report.decision == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
