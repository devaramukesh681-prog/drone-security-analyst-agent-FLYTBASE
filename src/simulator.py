from datetime import datetime, timezone
import argparse
import random

from .analyzer import DroneSecurityAnalyzer
from .models import Detection, Frame, Telemetry
from .store import EventStore


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def generate_telemetry(emergency: bool = False) -> Telemetry:
    return Telemetry(
        timestamp=utc_now(),
        latitude=37.7745 if not emergency else 37.7800,
        longitude=-122.4185 if not emergency else -122.4210,
        altitude_m=95 if not emergency else 125,
        battery_pct=55 if not emergency else 10,
        speed_mps=8.0,
        signal_strength_dbm=-65 if not emergency else -95,
    )


def generate_frame(frame_number: int, vehicle: bool = False, emergency: bool = False) -> Frame:
    detections = []
    if vehicle:
        detections.append(Detection("car", 0.91, 120, 80, 200, 110))
    if emergency:
        detections.append(Detection("fire", 0.88, 300, 150, 100, 90))
    return Frame(f"frame-{frame_number:06d}", utc_now(), detections)


def run(count: int, db_path: str) -> None:
    store = EventStore(db_path)
    analyzer = DroneSecurityAnalyzer()
    try:
        for number in range(1, count + 1):
            emergency = number == count
            vehicle = random.choice([True, False]) or number == 2
            telemetry = generate_telemetry(emergency)
            frame = generate_frame(number, vehicle, emergency)
            store.index_telemetry(telemetry)
            store.index_frame(frame)
            alerts = analyzer.analyze(telemetry, frame)
            for alert in alerts:
                store.index_alert(alert)
                print(f"[{alert.severity.upper()}] {alert.type}: {alert.message}")
        print(f"Processed {count} frames; stored in {db_path}")
    finally:
        store.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate a drone security monitoring run")
    parser.add_argument("--frames", type=int, default=10)
    parser.add_argument("--db", default="events.db")
    args = parser.parse_args()
    run(args.frames, args.db)


if __name__ == "__main__":
    main()
