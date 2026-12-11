"""Day 5: Semantic Visual Regression & Layout Perception."""

from __future__ import annotations

from dataclasses import dataclass
from typing import AbstractSet, Sequence

from .grounding import BoundingBox, compute_iou


@dataclass(frozen=True)
class LayoutElement:
    element_id: str
    role: str
    text: str
    box: BoundingBox
    contrast_ratio: float = 7.0
    critical: bool = False


@dataclass(frozen=True)
class SemanticDiffResult:
    passed: bool
    ignored_dynamic_changes: tuple[str, ...]
    missing_critical_ids: tuple[str, ...]
    overlapping_pairs: tuple[tuple[str, str], ...]
    clipped_ids: tuple[str, ...]
    contrast_failures: tuple[str, ...]


def diff_semantic_layout(
    baseline: Sequence[LayoutElement],
    candidate: Sequence[LayoutElement],
    viewport_w: float = 390.0,
    viewport_h: float = 844.0,
    dynamic_ids: AbstractSet[str] = frozenset(),
    min_contrast: float = 4.5,
    max_overlap_iou: float = 0.05,
) -> SemanticDiffResult:
    """Detect semantic visual regressions while ignoring benign dynamic text/pixel churn."""
    base_map = {el.element_id: el for el in baseline}
    cand_map = {el.element_id: el for el in candidate}

    ignored_dynamic: list[str] = []
    missing_critical: list[str] = []
    clipped: list[str] = []
    contrast_failures: list[str] = []
    overlaps: list[tuple[str, str]] = []

    for el_id, b_el in base_map.items():
        if el_id not in cand_map:
            if b_el.critical:
                missing_critical.append(el_id)
            continue
        c_el = cand_map[el_id]
        if el_id in dynamic_ids and c_el.text != b_el.text:
            ignored_dynamic.append(el_id)

    for c_el in candidate:
        if (
            c_el.box.x < 0
            or c_el.box.y < 0
            or c_el.box.x2 > viewport_w
            or c_el.box.y2 > viewport_h
        ):
            clipped.append(c_el.element_id)
        if c_el.contrast_ratio < min_contrast:
            contrast_failures.append(c_el.element_id)

    cand_list = list(candidate)
    for i in range(len(cand_list)):
        for j in range(i + 1, len(cand_list)):
            iou = compute_iou(cand_list[i].box, cand_list[j].box)
            if iou > max_overlap_iou:
                overlaps.append((cand_list[i].element_id, cand_list[j].element_id))

    passed = (
        len(missing_critical) == 0
        and len(overlaps) == 0
        and len(clipped) == 0
        and len(contrast_failures) == 0
    )

    return SemanticDiffResult(
        passed=passed,
        ignored_dynamic_changes=tuple(sorted(ignored_dynamic)),
        missing_critical_ids=tuple(sorted(missing_critical)),
        overlapping_pairs=tuple(overlaps),
        clipped_ids=tuple(sorted(clipped)),
        contrast_failures=tuple(sorted(contrast_failures)),
    )
