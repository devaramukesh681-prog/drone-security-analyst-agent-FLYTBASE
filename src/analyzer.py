from __future__ import annotations

from typing import Iterable

from .models import Alert, Frame, Telemetry


class DroneSecurityAnalyzer:
    """Rule-based, dependency-free prototype analyzer."""

    def __init__(self, geofence_bounds: dict[str, float] | None = None) -> None:
        self.geofence_bounds = geofence_bounds or {
            "min_lat": 37.7740,
            "max_lat": 37.7750,
            "min_lon": -122.4190,
            "max_lon": -122.4180,
        }

    def analyze_telemetry(self, telemetry: Telemetry) -> list[Alert]:
        alerts: list[Alert] = []
        bounds = self.geofence_bounds

        if telemetry.battery_pct <= 15:
            alerts.append(Alert("critical", "low_battery", "Battery below 15%; return to base", telemetry.timestamp))
        elif telemetry.battery_pct <= 25:
            alerts.append(Alert("warning", "low_battery", "Battery below 25%", telemetry.timestamp))

        if not (bounds["min_lat"] <= telemetry.latitude <= bounds["max_lat"] and
                bounds["min_lon"] <= telemetry.longitude <= bounds["max_lon"]):
            alerts.append(Alert("critical", "geofence_breach", "Drone outside configured geofence", telemetry.timestamp))

        if telemetry.altitude_m > 120:
            alerts.append(Alert("warning", "altitude_limit", "Altitude exceeds 120 m", telemetry.timestamp))
        if telemetry.signal_strength_dbm < -90:
            alerts.append(Alert("warning", "signal_loss", "Weak telemetry signal", telemetry.timestamp))

        return alerts

    def analyze_frame(self, frame: Frame) -> list[Alert]:
        alerts: list[Alert] = []
        vehicle_labels = {"car", "truck", "bus", "motorcycle"}

        for detection in frame.detections:
            if detection.confidence < 0.5:
                continue
            if detection.label in vehicle_labels:
                alerts.append(Alert("info", "vehicle_detected", f"Vehicle detected ({detection.label}, {detection.confidence:.0%})", frame.timestamp))
            if detection.label in {"person", "intruder"}:
                alerts.append(Alert("warning", "person_detected", f"Person detected at frame {frame.frame_id}", frame.timestamp))
            if detection.label in {"fire", "smoke", "weapon"}:
                alerts.append(Alert("critical", "emergency", f"Emergency indicator: {detection.label}", frame.timestamp))

        return alerts

    def analyze(self, telemetry: Telemetry, frame: Frame | None = None) -> list[Alert]:
        alerts = self.analyze_telemetry(telemetry)
        if frame:
            alerts.extend(self.analyze_frame(frame))
        return alerts
