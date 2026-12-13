#!/usr/bin/env python3
"""Analyse synthetic service telemetry and emit an actionable incident summary.

Standard-library only. This is a demonstration artefact, not a paging or
remediation agent.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


DEFAULT_THRESHOLDS = {
    "availability_percent": 99.9,
    "event_completeness_percent": 99.0,
    "freshness_window_percent": 95.0,
    "freshness_max_age_seconds": 300.0,
    "latency_p95_ms": 1000.0,
}


class TelemetryError(ValueError):
    """Raised when the input telemetry is invalid."""


def _number(sample: dict[str, Any], field: str, *, minimum: float = 0) -> float:
    value = sample.get(field)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TelemetryError(f"{field} must be a number")
    if value < minimum:
        raise TelemetryError(f"{field} must be >= {minimum}")
    return float(value)


def validate_payload(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise TelemetryError("top-level JSON value must be an object")
    service = payload.get("service")
    samples = payload.get("samples")
    if not isinstance(service, str) or not service.strip():
        raise TelemetryError("service must be a non-empty string")
    if not isinstance(samples, list) or not samples:
        raise TelemetryError("samples must be a non-empty array")

    for index, sample in enumerate(samples):
        prefix = f"samples[{index}]"
        if not isinstance(sample, dict):
            raise TelemetryError(f"{prefix} must be an object")
        timestamp = sample.get("timestamp")
        if not isinstance(timestamp, str):
            raise TelemetryError(f"{prefix}.timestamp must be an ISO-8601 string")
        try:
            datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError as exc:
            raise TelemetryError(f"{prefix}.timestamp is invalid") from exc

        total = _number(sample, "requests_total")
        successful = _number(sample, "requests_successful")
        expected = _number(sample, "events_expected")
        processed = _number(sample, "events_processed")
        _number(sample, "oldest_event_age_seconds")
        latencies = sample.get("latency_ms")
        if not isinstance(latencies, list) or not latencies:
            raise TelemetryError(f"{prefix}.latency_ms must be a non-empty array")
        for latency in latencies:
            if isinstance(latency, bool) or not isinstance(latency, (int, float)) or latency < 0:
                raise TelemetryError(f"{prefix}.latency_ms values must be non-negative numbers")
        if successful > total:
            raise TelemetryError(f"{prefix}.requests_successful cannot exceed requests_total")
        if processed > expected:
            raise TelemetryError(f"{prefix}.events_processed cannot exceed events_expected")
    return payload


def percentile(values: list[float], percentile_value: float) -> float:
    """Nearest-rank percentile; returns 0 for an empty collection."""
    if not values:
        return 0.0
    if not 0 < percentile_value <= 100:
        raise ValueError("percentile_value must be in (0, 100]")
    ordered = sorted(values)
    rank = max(1, math.ceil((percentile_value / 100) * len(ordered)))
    return float(ordered[rank - 1])


def analyse(payload: dict[str, Any], thresholds: dict[str, float] | None = None) -> dict[str, Any]:
    payload = validate_payload(payload)
    limits = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    samples = payload["samples"]

    total_requests = sum(int(s["requests_total"]) for s in samples)
    successful_requests = sum(int(s["requests_successful"]) for s in samples)
    expected_events = sum(int(s["events_expected"]) for s in samples)
    processed_events = sum(int(s["events_processed"]) for s in samples)
    latency_values = [float(v) for s in samples for v in s["latency_ms"]]

    availability = (successful_requests / total_requests * 100) if total_requests else 100.0
    completeness = (processed_events / expected_events * 100) if expected_events else 100.0
    fresh_windows = sum(
        1 for s in samples
        if float(s["oldest_event_age_seconds"]) <= limits["freshness_max_age_seconds"]
    )
    freshness_percent = fresh_windows / len(samples) * 100

    metrics = {
        "availability_percent": round(availability, 4),
        "event_completeness_percent": round(completeness, 4),
        "freshness_windows_within_threshold_percent": round(freshness_percent, 4),
        "oldest_event_age_seconds_max": round(max(float(s["oldest_event_age_seconds"]) for s in samples), 2),
        "latency_ms": {
            "p50": round(percentile(latency_values, 50), 2),
            "p95": round(percentile(latency_values, 95), 2),
            "p99": round(percentile(latency_values, 99), 2),
            "observations": len(latency_values),
        },
        "request_counts": {
            "total": total_requests,
            "successful": successful_requests,
            "failed": total_requests - successful_requests,
        },
        "event_counts": {
            "expected": expected_events,
            "processed": processed_events,
            "not_processed": expected_events - processed_events,
        },
        "observation_windows": len(samples),
    }

    breaches: list[dict[str, Any]] = []
    checks = [
        ("availability_percent", availability, limits["availability_percent"], "min"),
        ("event_completeness_percent", completeness, limits["event_completeness_percent"], "min"),
        ("freshness_windows_within_threshold_percent", freshness_percent, limits["freshness_window_percent"], "min"),
        ("latency_p95_ms", metrics["latency_ms"]["p95"], limits["latency_p95_ms"], "max"),
    ]
    for name, actual, target, direction in checks:
        breached = actual < target if direction == "min" else actual > target
        if breached:
            breaches.append({
                "sli": name,
                "actual": round(actual, 4),
                "target": target,
                "condition": f">= {target}" if direction == "min" else f"<= {target}",
            })

    if any(b["sli"] == "availability_percent" for b in breaches):
        severity = "SEV-1"
    elif breaches:
        severity = "SEV-2"
    else:
        severity = "OK"

    recommendations = []
    if any(b["sli"] == "availability_percent" for b in breaches):
        recommendations.append("Check request error rate by endpoint and dependency; mitigate the failing path before making further changes.")
    if any(b["sli"] == "freshness_windows_within_threshold_percent" for b in breaches):
        recommendations.append("Inspect queue age, consumer lag, partition skew and downstream processing latency; protect event ordering and replay safety.")
    if any(b["sli"] == "event_completeness_percent" for b in breaches):
        recommendations.append("Reconcile source acknowledgements against processed event IDs; identify gaps and use a controlled, idempotent replay.")
    if any(b["sli"] == "latency_p95_ms" for b in breaches):
        recommendations.append("Trace the slow request path and compare service, queue and dependency latency before scaling.")
    if not breaches:
        recommendations.append("No configured threshold breach detected. Continue monitoring and validate that telemetry coverage is complete.")

    return {
        "service": payload["service"],
        "status": "DEGRADED" if breaches else "HEALTHY",
        "severity": severity,
        "metrics": metrics,
        "thresholds": limits,
        "breaches": breaches,
        "recommended_actions": recommendations,
        "analysis_notes": [
            "Availability and event completeness are count-weighted across all supplied windows.",
            "Freshness is evaluated per window using oldest_event_age_seconds.",
            "Latency percentiles use nearest-rank over the raw observations supplied in this synthetic dataset.",
            "This output is advisory; it does not page, change infrastructure or perform remediation.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Path to input telemetry JSON")
    parser.add_argument("--output", help="Optional path for the JSON incident summary")
    args = parser.parse_args(argv)

    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        result = analyse(payload)
        rendered = json.dumps(result, indent=2)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
        return 0
    except (OSError, json.JSONDecodeError, TelemetryError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
