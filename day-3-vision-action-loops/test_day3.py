import unittest

from mobilelab.vision_loop import AgentAction, ScreenState, evaluate_vision_action_loop


class TestDay3VisionActionLoop(unittest.TestCase):
    def test_clean_trajectory_handles_os_permission_modal_and_reaches_goal(self) -> None:
        trajectory = [
            AgentAction(1, "tap", "Checkout", ScreenState("cart", "h1", modal_overlay="Allow Location?")),
            AgentAction(2, "dismiss_modal", "Allow While Using", ScreenState("shipping", "h2")),
            AgentAction(3, "tap", "Continue to Payment", ScreenState("payment", "h3")),
            AgentAction(4, "tap", "Place Order", ScreenState("order_confirmed", "h4")),
            AgentAction(5, "done", "Verify Confirmation", ScreenState("order_confirmed", "h4")),
        ]
        res = evaluate_vision_action_loop(trajectory, goal_screen_id="order_confirmed", max_steps=8)
        self.assertTrue(res.passed, res.reasons)
        self.assertTrue(res.reached_goal)
        self.assertFalse(res.stuck_loop_detected)
        self.assertFalse(res.unhandled_modal_detected)

    def test_detects_infinite_stuck_loop_on_identical_screenshots(self) -> None:
        trajectory = [
            AgentAction(1, "tap", "Pay Now", ScreenState("payment", "stuck_hash")),
            AgentAction(2, "tap", "Pay Now", ScreenState("payment", "stuck_hash")),
            AgentAction(3, "tap", "Pay Now", ScreenState("payment", "stuck_hash")),
            AgentAction(4, "tap", "Pay Now", ScreenState("order_confirmed", "h_ok")),
        ]
        res = evaluate_vision_action_loop(
            trajectory, goal_screen_id="order_confirmed", max_consecutive_same_hash=2
        )
        self.assertFalse(res.passed)
        self.assertTrue(res.stuck_loop_detected)

    def test_detects_ignored_modal_and_premature_done(self) -> None:
        trajectory = [
            AgentAction(1, "tap", "Checkout", ScreenState("cart", "h1", modal_overlay="Push Permission")),
            AgentAction(2, "tap", "Pay Now", ScreenState("cart", "h1")),
            AgentAction(3, "done", "Finish", ScreenState("cart", "h1")),
        ]
        res = evaluate_vision_action_loop(trajectory, goal_screen_id="order_confirmed")
        self.assertFalse(res.passed)
        self.assertTrue(res.unhandled_modal_detected)
        self.assertTrue(res.premature_done_detected)


if __name__ == "__main__":
    unittest.main()
