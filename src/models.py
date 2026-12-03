from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class Telemetry:
    timestamp: str
    latitude: float
    longitude: float
    altitude_m: float
    battery_pct: float
    speed_mps: float
    signal_strength_dbm: float

    @classmethod
    def now(cls, **values: Any) -> "Telemetry":
        return cls(timestamp=datetime.now(timezone.utc).isoformat(), **values)


@dataclass
class Detection:
    label: str
    confidence: float
    x: int
    y: int
    width: int
    height: int


@dataclass
class Frame:
    frame_id: str
    timestamp: str
    detections: list[Detection] = field(default_factory=list)


@dataclass
class Alert:
    severity: str
    type: str
    message: str
    timestamp: str
