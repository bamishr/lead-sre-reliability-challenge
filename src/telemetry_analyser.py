#!/usr/bin/env python3
"""Analyse synthetic telemetry for a threat-intelligence processing platform."""
import argparse
import json
import math
from pathlib import Path


def percentile(values, percentile_value):
    """Nearest-rank percentile; returns None for an empty sample."""
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, math.ceil(percentile_value / 100 * len(ordered)))
    return ordered[rank - 1]


def analyse(data):
    requests = data.get("api_requests", [])
    if not requests:
        raise ValueError("api_requests must contain at least one request")

    total = len(requests)
    failed = sum(1 for request in requests if request.get("status_code", 500) >= 500)
    successful = total - failed
    availability = successful / total * 100
    error_rate = failed / total * 100
    latencies = [request["latency_ms"] for request in requests]
    p95 = percentile(latencies, 95)

    events = data.get("events", {})
    received = events.get("received", 0)
    processed = events.get("processed", 0)
    if received <= 0 or processed < 0 or processed > received:
        raise ValueError("events requires received > 0 and 0 <= processed <= received")

    freshness_limit = data.get("thresholds", {}).get("freshness_limit_seconds", 300)
    event_ages = events.get("ages_seconds", [])
    if not event_ages:
        raise ValueError("events.ages_seconds must contain at least one event age")
    fresh_count = sum(1 for age in event_ages if age <= freshness_limit)
    freshness = fresh_count / len(event_ages) * 100
    completeness = processed / received * 100
    queue_lag = data.get("queue", {}).get("oldest_message_age_seconds")
    if queue_lag is None:
        raise ValueError("queue.oldest_message_age_seconds is required")

    thresholds = data.get("thresholds", {})
    limits = {
        "availability_min_percent": thresholds.get("availability_min_percent", 99.9),
        "error_rate_max_percent": thresholds.get("error_rate_max_percent", 1.0),
        "p95_latency_max_ms": thresholds.get("p95_latency_max_ms", 1000),
        "queue_lag_max_seconds": thresholds.get("queue_lag_max_seconds", 300),
        "freshness_min_percent": thresholds.get("freshness_min_percent", 95.0),
        "completeness_min_percent": thresholds.get("completeness_min_percent", 99.0),
    }

    metrics = {
        "availability_percent": round(availability, 2),
        "error_rate_percent": round(error_rate, 2),
        "p95_latency_ms": p95,
        "queue_oldest_message_age_seconds": queue_lag,
        "event_freshness_percent": round(freshness, 2),
        "event_completeness_percent": round(completeness, 2),
    }

    checks = [
        ("availability", availability, limits["availability_min_percent"], "min", "%", "Investigate API and dependency failures."),
        ("error_rate", error_rate, limits["error_rate_max_percent"], "max", "%", "Inspect failing requests and downstream dependencies."),
        ("p95_latency", p95, limits["p95_latency_max_ms"], "max", "ms", "Trace slow requests and check saturation."),
        ("queue_lag", queue_lag, limits["queue_lag_max_seconds"], "max", "seconds", "Check consumer health, throughput and poison messages."),
        ("event_freshness", freshness, limits["freshness_min_percent"], "min", "%", "Check queue age and processing delays."),
        ("event_completeness", completeness, limits["completeness_min_percent"], "min", "%", "Reconcile source acknowledgements against processed event IDs."),
    ]

    incidents = []
    for name, value, limit, direction, unit, action in checks:
        breached = value < limit if direction == "min" else value > limit
        if breached:
            incidents.append({
                "service": name,
                "severity": "critical" if name in ("availability", "event_completeness") else "high",
                "measured_value": value,
                "threshold": limit,
                "unit": unit,
                "summary": f"{name.replace('_', ' ')} breached its threshold",
                "recommended_action": action,
            })

    return {
        "platform": data.get("platform", "synthetic-threat-intelligence-platform"),
        "status": "DEGRADED" if incidents else "HEALTHY",
        "metrics": metrics,
        "incidents": incidents,
        "incident_count": len(incidents),
        "notes": [
            "Synthetic demonstration only; no live services or external systems are queried.",
            "Availability and error rate use the supplied request sample.",
            "Freshness uses supplied event ages; completeness uses received and processed counts.",
            "P95 uses the nearest-rank method and is meaningful only with a representative sample."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input telemetry JSON")
    parser.add_argument("--output", help="Optional path for the JSON summary")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        result = analyse(data)
        rendered = json.dumps(result, indent=2)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"ERROR: {error}\n")


if __name__ == "__main__":
    main()
