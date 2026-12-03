import os
import tempfile
import unittest

from src.models import Alert, Detection, Frame, Telemetry
from src.store import EventStore


class StoreTests(unittest.TestCase):
    def setUp(self) -> None:
        handle, self.path = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        os.unlink(self.path)
        self.store = EventStore(self.path)

    def tearDown(self) -> None:
        self.store.close()
        os.unlink(self.path)

    def test_frame_and_alert_are_indexed(self):
        frame = Frame("frame-test", "2026-12-03T12:00:00+00:00",
                      [Detection("car", 0.9, 1, 2, 30, 20)])
        telemetry = Telemetry("2026-12-03T12:00:00+00:00", 37.7745, -122.4185,
                             80, 60, 5, -70)
        self.store.index_frame(frame)
        self.store.index_telemetry(telemetry)
        alert_id = self.store.index_alert(Alert("info", "vehicle_detected", "test", frame.timestamp))

        self.assertGreater(alert_id, 0)
        alerts = self.store.query_alerts()
        self.assertEqual(1, len(alerts))


if __name__ == "__main__":
    unittest.main()
