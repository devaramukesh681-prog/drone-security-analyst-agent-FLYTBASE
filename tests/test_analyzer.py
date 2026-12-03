import unittest

from src.analyzer import DroneSecurityAnalyzer
from src.models import Detection, Frame, Telemetry


class AnalyzerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.analyzer = DroneSecurityAnalyzer()

    def telemetry(self, **changes):
        values = dict(timestamp="2026-12-03T12:00:00+00:00", latitude=37.7745,
                      longitude=-122.4185, altitude_m=80, battery_pct=60,
                      speed_mps=5, signal_strength_dbm=-70)
        values.update(changes)
        return Telemetry(**values)

    def test_vehicle_detection(self):
        frame = Frame("frame-1", "2026-12-03T12:00:00+00:00",
                      [Detection("car", 0.92, 10, 20, 100, 50)])
        alerts = self.analyzer.analyze_frame(frame)
        self.assertTrue(any(a.type == "vehicle_detected" for a in alerts))

    def test_emergency_detection(self):
        frame = Frame("frame-2", "2026-12-03T12:00:00+00:00",
                      [Detection("fire", 0.88, 10, 20, 100, 50)])
        alerts = self.analyzer.analyze_frame(frame)
        self.assertIn("emergency", [a.type for a in alerts])

    def test_low_battery(self):
        alerts = self.analyzer.analyze_telemetry(self.telemetry(battery_pct=12))
        self.assertIn("low_battery", [a.type for a in alerts])
        self.assertIn("critical", [a.severity for a in alerts])

    def test_geofence_breach(self):
        alerts = self.analyzer.analyze_telemetry(self.telemetry(latitude=38.0))
        self.assertIn("geofence_breach", [a.type for a in alerts])

    def test_low_confidence_detection_is_ignored(self):
        frame = Frame("frame-3", "2026-12-03T12:00:00+00:00",
                      [Detection("fire", 0.49, 10, 20, 100, 50)])
        self.assertEqual([], self.analyzer.analyze_frame(frame))


if __name__ == "__main__":
    unittest.main()
