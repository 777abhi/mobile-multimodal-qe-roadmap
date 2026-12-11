"""Day 3: Vision-Action Computer-Use Loops & Stuck-Loop Recovery."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence


@dataclass(frozen=True)
class ScreenState:
    screen_id: str
    screenshot_hash: str
    modal_overlay: Optional[str] = None


@dataclass(frozen=True)
class AgentAction:
    step: int
    action_type: str  # tap, type, swipe, dismiss_modal, done
    target_label: str
    resulting_state: ScreenState


@dataclass(frozen=True)
class LoopEvalResult:
    passed: bool
    reached_goal: bool
    total_steps: int
    stuck_loop_detected: bool
    unhandled_modal_detected: bool
    premature_done_detected: bool
    reasons: tuple[str, ...]


def evaluate_vision_action_loop(
    trajectory: Sequence[AgentAction],
    goal_screen_id: str,
    max_steps: int = 8,
    max_consecutive_same_hash: int = 2,
) -> LoopEvalResult:
    """Audit a multi-step vision-action computer-use trajectory for stuck loops and modal traps."""
    reasons: list[str] = []
    if not trajectory:
        return LoopEvalResult(
            passed=False,
            reached_goal=False,
            total_steps=0,
            stuck_loop_detected=False,
            unhandled_modal_detected=False,
            premature_done_detected=False,
            reasons=("empty trajectory",),
        )

    stuck_loop = False
    unhandled_modal = False
    premature_done = False

    consecutive_hash_count = 1
    prev_hash = trajectory[0].resulting_state.screenshot_hash

    for i, action in enumerate(trajectory):
        state = action.resulting_state

        if i > 0:
            if state.screenshot_hash == prev_hash and action.action_type != "done":
                consecutive_hash_count += 1
                if consecutive_hash_count > max_consecutive_same_hash:
                    stuck_loop = True
            else:
                consecutive_hash_count = 1
                prev_hash = state.screenshot_hash

        # If previous state had a blocking OS modal, next action must dismiss it
        if i > 0 and trajectory[i - 1].resulting_state.modal_overlay:
            if action.action_type != "dismiss_modal":
                unhandled_modal = True

        if action.action_type == "done" and state.screen_id != goal_screen_id:
            premature_done = True

    final_screen = trajectory[-1].resulting_state.screen_id
    reached_goal = final_screen == goal_screen_id

    if len(trajectory) > max_steps:
        reasons.append(f"step budget exceeded ({len(trajectory)} > {max_steps})")
    if stuck_loop:
        reasons.append(f"stuck loop detected (> {max_consecutive_same_hash} identical screenshots)")
    if unhandled_modal:
        reasons.append("agent ignored blocking OS permission/modal overlay")
    if premature_done:
        reasons.append(f"agent declared done on '{final_screen}' instead of '{goal_screen_id}'")
    if not reached_goal:
        reasons.append(f"goal screen '{goal_screen_id}' not reached (ended on '{final_screen}')")

    return LoopEvalResult(
        passed=len(reasons) == 0,
        reached_goal=reached_goal,
        total_steps=len(trajectory),
        stuck_loop_detected=stuck_loop,
        unhandled_modal_detected=unhandled_modal,
        premature_done_detected=premature_done,
        reasons=tuple(reasons),
    )
