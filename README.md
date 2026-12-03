# Drone Security Analyst Agent

A lightweight prototype that combines drone telemetry checks with simulated frame detections, emits real-time alerts, and indexes timestamped events in SQLite for later querying.

## Feature specification

**Value:** Give a drone operator one local, auditable stream for geofence, battery, signal, altitude, vehicle, person, and emergency events.

**Key requirements:**

- Process telemetry as structured timestamps and coordinates.
- Process simulated video frames containing labeled detections and confidence scores.
- Produce severity-ranked alerts (`critical`, `warning`, `info`).
- Index frames, telemetry, detections, and alerts by UTC timestamp.
- Support a console smoke run and automated tests.
- Use a dependency-light, local architecture suitable for a prototype.

## Architecture

```mermaid
flowchart LR
    A[Telemetry source] --> C[Analyzer]
    B[Simulated frame generator] --> C
    C --> D[Alert stream]
    C --> E[SQLite event store]
    E --> F[CLI query and tests]
```

- **Ingestion:** dataclass models define telemetry, frames, detections, and alerts.
- **Analysis:** rule-based checks run locally with no external API or model dependency.
- **Detection substitution:** `Detection` records represent results that could come from YOLO/OpenCV or another vision model.
- **Storage:** SQLite tables preserve telemetry, frame metadata/detections (JSON), and alerts.
- **Interface:** Python module and command-line simulator.

## Project structure

```text
src/models.py       Data models
src/analyzer.py     Telemetry and frame analysis
src/store.py        SQLite indexing and querying
src/simulator.py    Dynamic input simulator
src/__init__.py     Package marker
tests/              Automated unit tests
docs/               Report source and PDF
```

## Setup and run

Python 3.13+ is used for development. From the project root:

```powershell
python -m unittest discover -s tests -v
python -m src.simulator --frames 10 --db events.db
```

Reportlab is optional for PDF generation:

```powershell
python -m pip install reportlab
python docs/create_report.py
```

## Querying events

```python
from src.store import EventStore

store = EventStore("events.db")
print(store.query_alerts(severity="critical", limit=20))
store.close()
```

You can also inspect the database directly:

```powershell
sqlite3 events.db "select timestamp,severity,type,message from alerts order by id desc limit 20;"
```

## Detection and alert rules

- Battery <= 15%: `critical low_battery`; 15–25%: `warning`.
- Coordinates outside configured geofence: `critical geofence_breach`.
- Altitude > 120 m: `warning altitude_limit`.
- Signal < -90 dBm: `warning signal_loss`.
- Confidence < 50%: ignore the detection.
- Car/truck/bus/motorcycle: `info vehicle_detected`.
- Person/intruder: `warning person_detected`.
- Fire/smoke/weapon: `critical emergency`.

## Assumptions and limitations

- The prototype uses simulated detections rather than a live camera or flight controller.
- Rules are intentionally deterministic and explainable; they are not statistical anomaly detection.
- Simulated frame paths and byte payloads are omitted; each frame is identified by ID and metadata.
- “Real-time” means local stream processing, not a distributed or fault-tolerant production pipeline.
- The geofence is a configurable bounding box and is not a terrain-aware area.
- SQLite is suitable for a single-node prototype, but a production deployment would need queues and a replicated/object store.

## AI-assisted development

GitHub Copilot / MAI Code 2 Flash was used to scaffold the Python models, rules, storage adapter, tests, documentation, and PDF report. The implementation remained reviewable and local; no external AI API is called at runtime.

Suggested production integrations:

- **Vision:** ONNX or TensorRT model for edge inference, or YOLO-compatible detections exposed through a small adapter.
- **Telemetry:** MAVLink bridge plus schema validation.
- **Streaming:** MQTT or Kafka between ingestion and analyzer services.
- **Storage:** TimescaleDB/PostgreSQL for telemetry and object storage for frame payloads.
- **Assistant:** A retrieval layer over indexed alerts/frames for natural-language incident queries.

## Sprint outcomes

1. **Specification and architecture:** feature scope and local pipeline defined.
2. **Development:** analyzer, dataclasses, simulator, and CLI implemented.
3. **Indexing:** SQLite tables and timestamp indexes implemented.
4. **QA:** six automated tests cover vehicle, emergency, battery, geofence, confidence, and persistence behavior.
5. **Documentation:** this README plus a PDF project report.

