import unittest

from mobilelab.grounding import (
    BoundingBox,
    batch_grounding_accuracy,
    compute_center_hit,
    compute_iou,
    evaluate_grounding,
)


class TestDay1VisionGrounding(unittest.TestCase):
    def test_exact_iou_and_center_hit(self) -> None:
        target = BoundingBox(x=24, y=680, width=342, height=52)
        pred = BoundingBox(x=28, y=682, width=336, height=50)
        iou = compute_iou(pred, target)
        self.assertGreaterEqual(iou, 0.90)
        self.assertTrue(compute_center_hit(pred, target))

    def test_normalized_cross_device_grounding(self) -> None:
        # iPhone 15 Pro (393x852) vs Pixel 8 (412x915) normalized coordinates
        ios_target = BoundingBox(20, 720, 353, 52).normalize(393, 852)
        android_pred = BoundingBox(22, 774, 368, 56).normalize(412, 915)
        res = evaluate_grounding(
            label="Pay Now CTA",
            predicted=android_pred,
            ground_truth=ios_target,
            confidence=0.94,
            min_iou=0.80,
        )
        self.assertTrue(res.passed, res.reason)

    def test_catches_drifted_bounding_box_and_low_confidence(self) -> None:
        target = BoundingBox(x=24, y=680, width=342, height=52)
        drifted = BoundingBox(x=24, y=560, width=342, height=52)
        res = evaluate_grounding(
            label="Confirm Order",
            predicted=drifted,
            ground_truth=target,
            confidence=0.62,
            min_iou=0.70,
            min_confidence=0.75,
        )
        self.assertFalse(res.passed)
        self.assertEqual(res.iou, 0.0)
        self.assertFalse(res.center_hit)
        self.assertIn("IoU", res.reason)
        self.assertIn("confidence", res.reason)

    def test_batch_grounding_accuracy(self) -> None:
        target = BoundingBox(10, 10, 100, 50)
        r1 = evaluate_grounding("Btn A", BoundingBox(12, 11, 98, 48), target, 0.95)
        r2 = evaluate_grounding("Btn B", BoundingBox(10, 10, 100, 50), target, 0.92)
        r3 = evaluate_grounding("Btn C", BoundingBox(200, 200, 40, 40), target, 0.40)
        self.assertAlmostEqual(batch_grounding_accuracy([r1, r2, r3]), 0.6667, places=4)


if __name__ == "__main__":
    unittest.main()
