# Drone Security Analyst Agent — Project Report

**Date:** 3 December 2026

## Executive summary

The prototype ingests structured telemetry and simulated video detections, evaluates deterministic security/anomaly rules, emits severity-ranked alerts, and stores timestamped events in SQLite.

## Feature spec and architecture

The system provides geofence, battery, altitude, signal, vehicle, person, fire, smoke, and weapon monitoring. Inputs become dataclass records, an analyzer creates alerts, and the store persists telemetry, frame metadata/detections, and alerts. SQLite and a dependency-light Python implementation keep the prototype deployable on one machine.

## Tool choices and AI integration

GitHub Copilot / MAI Code 2 Flash assisted with implementation and documentation. Python dataclasses, SQLite, unittest, and ReportLab were selected for simplicity. The runtime is entirely local and makes no external AI API call.

## Assumptions

- WGS84 coordinates and UTC ISO 8601 timestamps.
- Simulated detections represent future vision-model output.
- The geofence is a bounding rectangle.
- Detection confidence below 50% is ignored.
- Real-time means immediate local processing, not distributed stream guarantees.

## Testing

Six tests cover vehicle detection, emergency detection, battery warnings, geofence breaches, low-confidence suppression, and frame/alert persistence.

## Limitations and next steps

Production deployment requires live telemetry/video adapters, durable queues, object storage, authentication, encryption, retention, operator acknowledgement, and end-to-end validation. Fire, smoke, and weapon detection require properly trained or licensed models rather than the simulated labels used here.

## Operational note

The agent is a decision-support prototype. All high-severity alerts should receive human review.
