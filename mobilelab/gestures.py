"""Day 2: Cross-Device Gesture, Biometric & App-Lifecycle Interrupt Simulation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Sequence

GestureType = Literal["tap", "double_tap", "swipe", "pinch_zoom", "long_press"]
InterruptType = Literal[
    "face_id_pass",
    "face_id_fail_fallback_pin",
    "touch_id_lockout",
    "app_background_resume",
    "incoming_call_interrupt",
]


@dataclass(frozen=True)
class GestureEvent:
    gesture_type: GestureType
    target_width_pt: float
    target_height_pt: float
    duration_ms: float
    velocity_pt_per_s: float = 0.0
    platform: Literal["ios", "android"] = "ios"


@dataclass(frozen=True)
class BiometricInterrupt:
    interrupt_type: InterruptType
    pin_fallback_available: bool = True
    background_duration_s: float = 0.0


@dataclass
class MobileSessionStateMachine:
    """Tracks mobile checkout/auth state across gestures and OS interrupts."""

    authenticated: bool = True
    cart_items: list[str] = field(default_factory=lambda: ["SKU-901", "SKU-442"])
    draft_form_preserved: bool = True
    locked_out: bool = False
    audit_log: list[str] = field(default_factory=list)

    def apply_interrupt(self, interrupt: BiometricInterrupt, session_ttl_s: float = 300.0) -> bool:
        if interrupt.interrupt_type == "face_id_pass":
            self.authenticated = True
            self.locked_out = False
            self.audit_log.append("face_id:pass")
            return True

        if interrupt.interrupt_type == "face_id_fail_fallback_pin":
            if interrupt.pin_fallback_available:
                self.authenticated = True
                self.audit_log.append("face_id:fail->pin_fallback:pass")
                return True
            self.authenticated = False
            self.audit_log.append("face_id:fail->no_fallback:blocked")
            return False

        if interrupt.interrupt_type == "touch_id_lockout":
            self.locked_out = True
            self.authenticated = False
            self.audit_log.append("touch_id:lockout->require_password_reauth")
            return False

        if interrupt.interrupt_type in ("app_background_resume", "incoming_call_interrupt"):
            if interrupt.background_duration_s > session_ttl_s:
                self.authenticated = False
                self.audit_log.append(f"{interrupt.interrupt_type}:reauth_required")
                return False
            self.audit_log.append(f"{interrupt.interrupt_type}:resumed_intact")
            return self.draft_form_preserved and len(self.cart_items) > 0

        return False


def evaluate_gesture_and_lifecycle(
    gestures: Sequence[GestureEvent],
    interrupts: Sequence[BiometricInterrupt],
    session_ttl_s: float = 300.0,
) -> dict[str, object]:
    """Validate touch-target ergonomics (HIG 44pt / Material 48dp) and interrupt resilience."""
    violations: list[str] = []

    for idx, g in enumerate(gestures):
        min_pt = 44.0 if g.platform == "ios" else 48.0
        if g.target_width_pt < min_pt or g.target_height_pt < min_pt:
            violations.append(
                f"gesture[{idx}] {g.gesture_type} on {g.platform}: target "
                f"{g.target_width_pt}x{g.target_height_pt} < {min_pt}x{min_pt}"
            )
        if g.gesture_type == "swipe" and not (120.0 <= g.velocity_pt_per_s <= 4000.0):
            violations.append(
                f"gesture[{idx}] swipe velocity {g.velocity_pt_per_s} pt/s out of bounds [120, 4000]"
            )
        if g.gesture_type == "long_press" and g.duration_ms < 500.0:
            violations.append(f"gesture[{idx}] long_press duration {g.duration_ms}ms < 500ms")

    sm = MobileSessionStateMachine()
    interrupt_outcomes: list[bool] = []
    for intr in interrupts:
        interrupt_outcomes.append(sm.apply_interrupt(intr, session_ttl_s=session_ttl_s))

    return {
        "passed": len(violations) == 0 and all(interrupt_outcomes),
        "violations": violations,
        "interrupt_outcomes": interrupt_outcomes,
        "authenticated": sm.authenticated,
        "locked_out": sm.locked_out,
        "audit_log": sm.audit_log,
    }
