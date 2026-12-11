"""Day 1: Vision-Grounded Mobile Element Grounding (IoU & Viewport Scaling)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class BoundingBox:
    """Axis-aligned bounding box in pixel or normalized viewport coordinates."""

    x: float
    y: float
    width: float
    height: float

    @property
    def x2(self) -> float:
        return self.x + max(0.0, self.width)

    @property
    def y2(self) -> float:
        return self.y + max(0.0, self.height)

    @property
    def area(self) -> float:
        return max(0.0, self.width) * max(0.0, self.height)

    @property
    def center(self) -> tuple[float, float]:
        return (self.x + self.width / 2.0, self.y + self.height / 2.0)

    def normalize(self, viewport_w: float, viewport_h: float) -> "BoundingBox":
        if viewport_w <= 0 or viewport_h <= 0:
            raise ValueError("Viewport dimensions must be positive")
        return BoundingBox(
            x=self.x / viewport_w,
            y=self.y / viewport_h,
            width=self.width / viewport_w,
            height=self.height / viewport_h,
        )


@dataclass(frozen=True)
class GroundingResult:
    label: str
    iou: float
    center_hit: bool
    confidence: float
    passed: bool
    reason: str


def compute_iou(box_a: BoundingBox, box_b: BoundingBox) -> float:
    """Compute exact Intersection-over-Union (IoU) between two bounding boxes."""
    inter_x1 = max(box_a.x, box_b.x)
    inter_y1 = max(box_a.y, box_b.y)
    inter_x2 = min(box_a.x2, box_b.x2)
    inter_y2 = min(box_a.y2, box_b.y2)

    inter_w = max(0.0, inter_x2 - inter_x1)
    inter_h = max(0.0, inter_y2 - inter_y1)
    inter_area = inter_w * inter_h

    union_area = box_a.area + box_b.area - inter_area
    if union_area <= 0.0:
        return 0.0
    return round(inter_area / union_area, 4)


def compute_center_hit(predicted: BoundingBox, target: BoundingBox) -> bool:
    """Return True if the predicted box center falls inside the ground-truth box."""
    cx, cy = predicted.center
    return (target.x <= cx <= target.x2) and (target.y <= cy <= target.y2)


def evaluate_grounding(
    label: str,
    predicted: BoundingBox,
    ground_truth: BoundingBox,
    confidence: float,
    min_iou: float = 0.70,
    min_confidence: float = 0.75,
    require_center_hit: bool = True,
) -> GroundingResult:
    """Evaluate a VLM element grounding prediction against ground truth."""
    iou = compute_iou(predicted, ground_truth)
    center_hit = compute_center_hit(predicted, ground_truth)

    reasons: list[str] = []
    if iou < min_iou:
        reasons.append(f"IoU {iou:.2f} < {min_iou:.2f}")
    if confidence < min_confidence:
        reasons.append(f"confidence {confidence:.2f} < {min_confidence:.2f}")
    if require_center_hit and not center_hit:
        reasons.append("predicted center missed target bounding box")

    passed = len(reasons) == 0
    return GroundingResult(
        label=label,
        iou=iou,
        center_hit=center_hit,
        confidence=round(confidence, 4),
        passed=passed,
        reason="ok" if passed else "; ".join(reasons),
    )


def batch_grounding_accuracy(results: Sequence[GroundingResult]) -> float:
    """Return proportion of grounded elements that passed all thresholds."""
    if not results:
        return 0.0
    passed_count = sum(1 for r in results if r.passed)
    return round(passed_count / len(results), 4)
