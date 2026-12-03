import json
import sqlite3
from pathlib import Path

from .models import Alert, Frame, Telemetry


class EventStore:
    def __init__(self, db_path: str | Path = "events.db") -> None:
        self.db_path = str(db_path)
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self._create_schema()

    def _create_schema(self) -> None:
        self.connection.executescript("""
        CREATE TABLE IF NOT EXISTS telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            altitude_m REAL NOT NULL,
            battery_pct REAL NOT NULL,
            speed_mps REAL NOT NULL,
            signal_strength_dbm REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS frames (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            frame_id TEXT UNIQUE NOT NULL,
            timestamp TEXT NOT NULL,
            detections TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            severity TEXT NOT NULL,
            type TEXT NOT NULL,
            message TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp);
        CREATE INDEX IF NOT EXISTS idx_frames_timestamp ON frames(timestamp);
        """)
        self.connection.commit()

    def index_telemetry(self, telemetry: Telemetry) -> None:
        self.connection.execute(
            "INSERT INTO telemetry VALUES (NULL, ?, ?, ?, ?, ?, ?, ?)",
            (telemetry.timestamp, telemetry.latitude, telemetry.longitude, telemetry.altitude_m,
             telemetry.battery_pct, telemetry.speed_mps, telemetry.signal_strength_dbm),
        )
        self.connection.commit()

    def index_frame(self, frame: Frame) -> None:
        detections = [vars(item) for item in frame.detections]
        self.connection.execute(
            "INSERT INTO frames (frame_id, timestamp, detections) VALUES (?, ?, ?) "
            "ON CONFLICT(frame_id) DO UPDATE SET timestamp=excluded.timestamp, detections=excluded.detections",
            (frame.frame_id, frame.timestamp, json.dumps(detections)),
        )
        self.connection.commit()

    def index_alert(self, alert: Alert) -> int:
        cursor = self.connection.execute(
            "INSERT INTO alerts (timestamp, severity, type, message) VALUES (?, ?, ?, ?)",
            (alert.timestamp, alert.severity, alert.type, alert.message),
        )
        self.connection.commit()
        return cursor.lastrowid

    def query_alerts(self, severity: str | None = None, limit: int = 100) -> list[dict]:
        if severity:
            rows = self.connection.execute(
                "SELECT * FROM alerts WHERE severity = ? ORDER BY id DESC LIMIT ?", (severity, limit)
            )
        else:
            rows = self.connection.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,))
        return [dict(row) for row in rows]

    def close(self) -> None:
        self.connection.close()
