import unittest

from mobilelab.offline_sync import SyncMutation, verify_crdt_convergence


class TestDay6OfflineSyncCRDT(unittest.TestCase):
    def test_concurrent_airplane_mode_edits_converge_deterministically(self) -> None:
        device_a_ops = [
            SyncMutation("op-a1", "cart-1", "shipping_speed", "standard", hlc_ts=100, device_id="ios-a"),
            SyncMutation("op-a2", "cart-1", "promo_code", "SAVE10", hlc_ts=105, device_id="ios-a"),
            SyncMutation("op-a3", "cart-1", "qty", 2, hlc_ts=110, device_id="ios-a"),
        ]
        device_b_ops = [
            SyncMutation("op-b1", "cart-1", "shipping_speed", "express", hlc_ts=108, device_id="android-b"),
            # Same HLC timestamp as op-a3 — tie-break by device_id ("ios-a" > "android-b")
            SyncMutation("op-b2", "cart-1", "qty", 5, hlc_ts=110, device_id="android-b"),
        ]

        res = verify_crdt_convergence(device_a_ops, device_b_ops)
        self.assertTrue(res["converged"])
        self.assertEqual(res["replica_a"], res["replica_b"])
        self.assertEqual(res["replica_a"]["cart-1"]["shipping_speed"], "express")
        self.assertEqual(res["replica_a"]["cart-1"]["promo_code"], "SAVE10")
        self.assertEqual(res["replica_a"]["cart-1"]["qty"], 2)
        self.assertEqual(res["total_ops_applied_a"], 5)
        self.assertEqual(res["total_ops_applied_b"], 5)


if __name__ == "__main__":
    unittest.main()
