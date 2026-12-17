import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from demo import detect, simulate


class DemoTest(unittest.TestCase):
    def test_simulation_is_deterministic(self):
        self.assertEqual(simulate(20, 7), simulate(20, 7))

    def test_detector_finds_injected_anomalies(self):
        alerts = detect(simulate(180, 42))
        metrics = {a.metric for a in alerts}
        self.assertIn("pressure_bar", metrics)
        self.assertIn("vibration_mm_s", metrics)
        self.assertIn("request_rate", metrics)
        self.assertTrue(all(a.recommended_action for a in alerts))


if __name__ == "__main__":
    unittest.main()
