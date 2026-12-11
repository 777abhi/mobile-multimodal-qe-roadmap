import unittest

from mobilelab.ci_gate import (
    DeviceShardResult,
    evaluate_mobile_release_gate,
    symbolicate_crash_trace,
)


SYMBOL_MAP = {
    "0x104a8c": "CheckoutViewController.submitPayment() + 84 (CheckoutVC.swift:142)",
    "0x208f10": "PaymentBridge.processApplePayToken() + 36 (PaymentBridge.swift:88)",
}


class TestDay7DeviceFarmCIGate(unittest.TestCase):
    def test_release_gate_passes_on_healthy_sharded_device_farm(self) -> None:
        shards = [
            DeviceShardResult("shard-ios-1", "iPhone 15 Pro", "iOS 18.2", 42, 0, 500, 1),
            DeviceShardResult("shard-and-1", "Pixel 8", "Android 15", 42, 0, 500, 0),
            DeviceShardResult("shard-ios-2", "iPhone SE 3", "iOS 17.6", 38, 0, 400, 1),
        ]
        report = evaluate_mobile_release_gate(
            grounding_accuracy=0.96,
            gesture_lifecycle_pass=True,
            vision_loop_pass=True,
            device_profile_pass=True,
            semantic_visual_pass=True,
            offline_crdt_converged=True,
            shards=shards,
            symbol_map=SYMBOL_MAP,
        )
        self.assertEqual(report.decision, "PASS")
        self.assertGreaterEqual(report.crash_free_rate_pct, 99.5)
        self.assertEqual(report.blocking_reasons, ())

    def test_release_gate_blocks_and_symbolicates_crash_on_regression(self) -> None:
        shards = [
            DeviceShardResult(
                "shard-ios-1",
                "iPhone 15 Pro",
                "iOS 18.2",
                40,
                2,
                200,
                5,
                raw_crash_addresses=("0x104a8c", "0x208f10"),
            ),
        ]
        report = evaluate_mobile_release_gate(
            grounding_accuracy=0.82,
            gesture_lifecycle_pass=True,
            vision_loop_pass=False,
            device_profile_pass=True,
            semantic_visual_pass=True,
            offline_crdt_converged=True,
            shards=shards,
            symbol_map=SYMBOL_MAP,
        )
        self.assertEqual(report.decision, "FAIL")
        self.assertEqual(len(report.symbolicated_crashes), 2)
        self.assertIn("CheckoutViewController.submitPayment()", report.symbolicated_crashes[0])
        self.assertGreaterEqual(len(report.blocking_reasons), 3)

    def test_symbolicates_unknown_frame_safely(self) -> None:
        out = symbolicate_crash_trace(["0xdeadbeef"], SYMBOL_MAP)
        self.assertEqual(out, ("0xdeadbeef -> UNKNOWN_SYMBOL(0xdeadbeef)",))


if __name__ == "__main__":
    unittest.main()
