import unittest

from mobilelab.gestures import (
    BiometricInterrupt,
    GestureEvent,
    evaluate_gesture_and_lifecycle,
)


class TestDay2GesturesAndBiometrics(unittest.TestCase):
    def test_valid_ios_and_android_gestures_with_biometric_fallback(self) -> None:
        gestures = [
            GestureEvent("tap", 48, 48, 80, platform="ios"),
            GestureEvent("swipe", 320, 64, 240, velocity_pt_per_s=950.0, platform="android"),
            GestureEvent("long_press", 56, 56, 650, platform="android"),
        ]
        interrupts = [
            BiometricInterrupt("face_id_fail_fallback_pin", pin_fallback_available=True),
            BiometricInterrupt("app_background_resume", background_duration_s=45.0),
            BiometricInterrupt("incoming_call_interrupt", background_duration_s=90.0),
        ]
        res = evaluate_gesture_and_lifecycle(gestures, interrupts, session_ttl_s=300.0)
        self.assertTrue(res["passed"])
        self.assertTrue(res["authenticated"])
        self.assertEqual(res["violations"], [])

    def test_flags_undersized_touch_target_and_slow_swipe(self) -> None:
        gestures = [
            GestureEvent("tap", 32, 32, 60, platform="ios"),  # < 44pt HIG
            GestureEvent("swipe", 200, 50, 400, velocity_pt_per_s=40.0, platform="android"),
        ]
        res = evaluate_gesture_and_lifecycle(gestures, [])
        self.assertFalse(res["passed"])
        self.assertEqual(len(res["violations"]), 2)

    def test_enforces_lockout_and_session_ttl_reauth(self) -> None:
        interrupts = [
            BiometricInterrupt("app_background_resume", background_duration_s=620.0),
            BiometricInterrupt("touch_id_lockout"),
        ]
        res = evaluate_gesture_and_lifecycle([], interrupts, session_ttl_s=300.0)
        self.assertFalse(res["passed"])
        self.assertTrue(res["locked_out"])
        self.assertFalse(res["authenticated"])


if __name__ == "__main__":
    unittest.main()
