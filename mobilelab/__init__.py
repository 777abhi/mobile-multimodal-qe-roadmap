"""Offline-first Python 3.10+ stdlib package for Autonomous Mobile & Multi-Modal Agent QE."""

from .grounding import BoundingBox, GroundingResult, compute_iou, compute_center_hit, evaluate_grounding
from .gestures import (
    GestureEvent,
    BiometricInterrupt,
    MobileSessionStateMachine,
    evaluate_gesture_and_lifecycle,
)
from .vision_loop import ScreenState, AgentAction, LoopEvalResult, evaluate_vision_action_loop
from .device_profiles import (
    DeviceTelemetrySample,
    DeviceProfileBudget,
    DeviceProfileResult,
    PROFILES,
    evaluate_device_profile,
)
from .visual_regression import (
    LayoutElement,
    SemanticDiffResult,
    diff_semantic_layout,
)
from .offline_sync import SyncMutation, OfflineSyncEngine, verify_crdt_convergence
from .ci_gate import (
    DeviceShardResult,
    MobileGateReport,
    symbolicate_crash_trace,
    evaluate_mobile_release_gate,
)

__all__ = [
    "BoundingBox",
    "GroundingResult",
    "compute_iou",
    "compute_center_hit",
    "evaluate_grounding",
    "GestureEvent",
    "BiometricInterrupt",
    "MobileSessionStateMachine",
    "evaluate_gesture_and_lifecycle",
    "ScreenState",
    "AgentAction",
    "LoopEvalResult",
    "evaluate_vision_action_loop",
    "DeviceTelemetrySample",
    "DeviceProfileBudget",
    "DeviceProfileResult",
    "PROFILES",
    "evaluate_device_profile",
    "LayoutElement",
    "SemanticDiffResult",
    "diff_semantic_layout",
    "SyncMutation",
    "OfflineSyncEngine",
    "verify_crdt_convergence",
    "DeviceShardResult",
    "MobileGateReport",
    "symbolicate_crash_trace",
    "evaluate_mobile_release_gate",
]
