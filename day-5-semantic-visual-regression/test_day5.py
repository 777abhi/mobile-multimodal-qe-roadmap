import unittest

from mobilelab.grounding import BoundingBox
from mobilelab.visual_regression import LayoutElement, diff_semantic_layout


class TestDay5SemanticVisualRegression(unittest.TestCase):
    def test_ignores_dynamic_timestamp_churn_without_false_positive(self) -> None:
        baseline = [
            LayoutElement("clock", "text", "10:15 AM", BoundingBox(20, 12, 80, 20), 8.2),
            LayoutElement("cta_pay", "button", "Pay $42.00", BoundingBox(20, 740, 350, 52), 7.5, critical=True),
        ]
        candidate = [
            LayoutElement("clock", "text", "10:16 AM", BoundingBox(20, 12, 80, 20), 8.2),
            LayoutElement("cta_pay", "button", "Pay $42.00", BoundingBox(20, 740, 350, 52), 7.5, critical=True),
        ]
        res = diff_semantic_layout(baseline, candidate, dynamic_ids={"clock"})
        self.assertTrue(res.passed)
        self.assertEqual(res.ignored_dynamic_changes, ("clock",))

    def test_catches_overlap_clipping_contrast_and_missing_cta(self) -> None:
        baseline = [
            LayoutElement("banner", "text", "Promo", BoundingBox(20, 100, 300, 40), 7.0),
            LayoutElement("cta_pay", "button", "Pay Now", BoundingBox(20, 740, 350, 52), 7.5, critical=True),
        ]
        candidate = [
            LayoutElement("banner", "text", "Promo", BoundingBox(20, 100, 300, 40), 3.1),
            LayoutElement("badge", "text", "NEW", BoundingBox(40, 105, 100, 35), 7.0),
            LayoutElement("offscreen_chip", "text", "Clipped", BoundingBox(360, 200, 80, 30), 7.0),
        ]
        res = diff_semantic_layout(baseline, candidate, viewport_w=390.0, viewport_h=844.0)
        self.assertFalse(res.passed)
        self.assertEqual(res.missing_critical_ids, ("cta_pay",))
        self.assertEqual(res.overlapping_pairs, (("banner", "badge"),))
        self.assertEqual(res.clipped_ids, ("offscreen_chip",))
        self.assertEqual(res.contrast_failures, ("banner",))


if __name__ == "__main__":
    unittest.main()
