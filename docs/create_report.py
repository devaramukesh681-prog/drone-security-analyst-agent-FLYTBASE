from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


OUTPUT = Path(__file__).with_name("drone_security_analyst_report.pdf")

sections = [
    ("Drone Security Analyst Agent", "Prototype report — 3 December 2026"),
    ("Executive summary", "The prototype demonstrates local ingestion of telemetry and simulated video detections, deterministic anomaly analysis, real-time console alerts, and SQLite indexing for querying. It is an operational foundation rather than a claim of production-grade aerial security."),
    ("Feature specification", "The agent must analyze structured telemetry, classify confidence-filtered frame detections, rank and emit alerts, and index observations with UTC timestamps and metadata. Primary operator value is rapid detection of geofence, battery, altitude, signal, vehicle, person, fire, smoke, and weapon conditions."),
    ("Architecture and data flow", "Telemetry and frame inputs enter Python dataclass models. The analyzer evaluates independent rules, then a caller forwards Alert objects to SQLite and to the console. SQLite stores telemetry, frame/detection JSON, and alerts. This one-process design is robust for a prototype and can later be separated behind MQTT, Kafka, or HTTP boundaries."),
    ("Tool choices", "Python provides concise, testable data structures and a standard SQLite library. SQLite avoids deployment infrastructure and enables indexed local queries. Dataclasses make input schemas explicit. ReportLab creates a portable PDF. GitHub Copilot / MAI Code 2 Flash assisted implementation and documentation; runtime behavior does not depend on any AI API."),
    ("Implementation", "src/models.py defines the schemas. src/analyzer.py implements explainable checks and confidence filtering. src/store.py indexes records and queries alerts. src/simulator.py generates frames and abnormal scenarios. tests/ contains unit tests for vehicle detection, emergency alerts, battery state, geofence breach, confidence thresholds, and storage."),
    ("Assumptions", "Coordinates use WGS84 decimal degrees. Timestamps are UTC ISO 8601 strings. Frames are metadata-only records in this prototype, while detection payloads contain bounding-box coordinates and confidence. The geofence is a configurable rectangle. A 50% confidence threshold reduces false alerts but is configurable."),
    ("Testing and results", "Six unittest cases pass. Coverage includes critical emergency and low-battery paths, vehicle detection, geofence violations, confidence suppression, and SQLite persistence/query behavior. Dynamic input testing is available through src.simulator with 10 frames by default; the final generated frame intentionally creates a low-battery, geofence, weak-signal, altitude, and fire scenario."),
    ("Security and operational considerations", "Validation should reject impossible coordinates, negative battery values, and timestamps outside policy ranges. Frame blobs, secrets, and database files should remain outside source control. Production alert delivery should use durable queues, authentication, encryption, retention policies, and operator acknowledgement. Human review remains required for high-impact decisions."),
    ("Limitations and next steps", "The simulator does not use real cameras or MAVLink; model inference is represented by Detection objects. The next iteration should add an OpenCV/ONNX/YOLO adapter, MAVLink ingestion, WebSocket or MQTT delivery, real frame/object storage, paginated queries, retention, rate limiting, and end-to-end integration tests."),
]


def main() -> None:
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4,
                            rightMargin=48, leftMargin=48,
                            topMargin=48, bottomMargin=48)
    styles = getSampleStyleSheet()
    story = []
    for index, (heading, body) in enumerate(sections):
        story.append(Paragraph(heading, styles["Title" if index == 0 else "Heading1"]))
        story.append(Spacer(1, 12 if index == 0 else 6))
        story.append(Paragraph(body, styles["Normal"]))
        story.append(Spacer(1, 12))
    doc.build(story)
    print(OUTPUT)


if __name__ == "__main__":
    main()
