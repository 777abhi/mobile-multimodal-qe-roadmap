import unittest

from mobilelab.device_profiles import (
    PROFILES,
    DeviceTelemetrySample,
    evaluate_device_profile,
)


class TestDay4DeviceProfiles(unittest.TestCase):
    def test_nominal_wifi_profile_passes(self) -> None:
        samples = [
            DeviceTelemetrySample(12.4, 35.2, 4.1, 210.0, 28.0, 0.0, retries=0),
            DeviceTelemetrySample(14.1, 36.0, 4.3, 215.0, 31.0, 0.0, retries=0),
            DeviceTelemetrySample(15.2, 36.4, 4.4, 218.0, 33.0, 0.1, retries=0),
            DeviceTelemetrySample(13.8, 36.1, 4.2, 220.0, 29.0, 0.0, retries=0),
            DeviceTelemetrySample(16.0, 36.8, 4.5, 224.0, 35.0, 0.0, retries=0),
        ]
        res = evaluate_device_profile(samples, PROFILES["wifi_nominal"])
        self.assertTrue(res.passed, res.breaches)
        self.assertLessEqual(res.p95_frame_ms, 16.67)
        self.assertEqual(res.jank_pct, 0.0)

    def test_detects_thermal_throttling_jank_and_retry_storm(self) -> None:
        samples = [
            DeviceTelemetrySample(28.5, 44.5, 11.2, 410.0, 480.0, 8.0, retries=2),
            DeviceTelemetrySample(34.2, 46.1, 12.8, 430.0, 620.0, 12.0, retries=3),
            DeviceTelemetrySample(31.0, 45.8, 12.0, 425.0, 510.0, 9.0, retries=2),
        ]
        res = evaluate_device_profile(samples, PROFILES["lte_commute"])
        self.assertFalse(res.passed)
        self.assertGreaterEqual(len(res.breaches), 4)
        self.assertEqual(res.jank_pct, 100.0)


if __name__ == "__main__":
    unittest.main()
