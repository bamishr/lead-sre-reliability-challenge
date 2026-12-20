#!/usr/bin/env python3
"""Analyse synthetic telemetry for a threat-intelligence processing platform.

Reads one telemetry snapshot, calculates six reliability indicators, compares
them with thresholds and writes a structured incident summary.
"""
import argparse
import json
import math
from pathlib import Path

DEFAULT_THRESHOLDS = {
    "availability_min_percent": 99.9,
    "error_rate_max_percent": 1.0,
    "p95_latency_max_ms": 1000,
    "queue_lag_max_seconds": 300,
    "freshness_min_percent": 95.0,
    "completeness_min_percent": 99.0,
}
DEFAULT_FRESHNESS_LIMIT_SECONDS = 300

# indicator, threshold name, "min" or "max", unit, severity, first action
CHECKS = [
    ("availability", "availability_min_percent", "min", "%", "critical",
     "Investigate API and dependency failures; compare against recent deployments."),
    ("error_rate", "error_rate_max_percent", "max", "%", "high",
     "Inspect failing requests and downstream dependencies."),
    ("p95_latency", "p95_latency_max_ms", "max", "ms", "high",
     "Trace slow requests and check saturation."),
    ("queue_lag", "queue_lag_max_seconds", "max", "seconds", "high",
     "Check consumer health, throughput and poison messages."),
    ("event_freshness", "freshness_min_percent", "min", "%", "high",
     "Check queue age, worker throughput and downstream processing delay."),
    ("event_completeness", "completeness_min_percent", "min", "%", "critical",
     "Reconcile source acknowledgements against processed event IDs before replay."),
]


# --- Input checking helpers -------------------------------------------------

def _number(value, name, *, minimum=None, maximum=None):
    """Return a finite number, rejecting booleans and out-of-range values."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{name} must be at most {maximum}")
    return value


def _mapping(value, name):
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def percentile(values, percentile_value):
    """Nearest-rank percentile; returns None for an empty sample."""
    if not isinstance(values, (list, tuple)):
        raise ValueError("values must be a list or tuple")
    p = _number(percentile_value, "percentile", minimum=0, maximum=100)
    if not values:
        return None
    ordered = sorted(_number(v, "percentile sample value", minimum=0) for v in values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


# --- Reading each part of the snapshot --------------------------------------

def _read_requests(data):
    """Return (eligible, failed, excluded_4xx, latencies) from api_requests.

    2xx/3xx count as success and 5xx as failure. 4xx are caller errors and are
    excluded from availability. Latency uses every supplied request.
    """
    requests = data.get("api_requests")
    if not isinstance(requests, list) or not requests:
        raise ValueError("api_requests must be a non-empty list")

    eligible = failed = excluded_4xx = 0
    latencies = []
    for index, raw in enumerate(requests):
        request = _mapping(raw, f"api_requests[{index}]")
        status = request.get("status_code")
        if isinstance(status, bool) or not isinstance(status, int) or not 100 <= status <= 599:
            raise ValueError(f"api_requests[{index}].status_code must be an HTTP status code from 100 to 599")
        latencies.append(_number(request.get("latency_ms"), f"api_requests[{index}].latency_ms", minimum=0))
        if 200 <= status <= 399:
            eligible += 1
        elif 500 <= status <= 599:
            eligible += 1
            failed += 1
        elif 400 <= status <= 499:
            excluded_4xx += 1

    if eligible == 0:
        raise ValueError("api_requests must contain at least one eligible 2xx/3xx/5xx response")
    return eligible, failed, excluded_4xx, latencies


def _read_events(data, freshness_limit):
    """Return (freshness_percent, completeness_percent)."""
    events = _mapping(data.get("events", {}), "events")
    received, processed = events.get("received"), events.get("processed")
    for name, value in (("events.received", received), ("events.processed", processed)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{name} must be an integer")
    if received <= 0 or processed < 0 or processed > received:
        raise ValueError("events requires received > 0 and 0 <= processed <= received")

    ages = events.get("ages_seconds")
    if not isinstance(ages, list) or not ages:
        raise ValueError("events.ages_seconds must be a non-empty list")
    ages = [_number(age, f"events.ages_seconds[{i}]", minimum=0) for i, age in enumerate(ages)]

    freshness = sum(1 for age in ages if age <= freshness_limit) / len(ages) * 100
    completeness = processed / received * 100
    return freshness, completeness


def _read_thresholds(data):
    """Return (limits, freshness_limit_seconds), using defaults where missing."""
    supplied = _mapping(data.get("thresholds", {}), "thresholds")
    limits = {}
    for name, default in DEFAULT_THRESHOLDS.items():
        maximum = 100 if name.endswith("_percent") else None
        limits[name] = _number(supplied.get(name, default), name, minimum=0, maximum=maximum)
    freshness_limit = _number(
        supplied.get("freshness_limit_seconds", DEFAULT_FRESHNESS_LIMIT_SECONDS),
        "thresholds.freshness_limit_seconds",
        minimum=0,
    )
    return limits, freshness_limit


# --- Main analysis ----------------------------------------------------------

def analyse(data):
    """Analyse one telemetry snapshot and return metrics plus threshold breaches."""
    data = _mapping(data, "input")
    limits, freshness_limit = _read_thresholds(data)
    eligible, failed, excluded_4xx, latencies = _read_requests(data)
    freshness, completeness = _read_events(data, freshness_limit)
    queue = _mapping(data.get("queue", {}), "queue")
    queue_lag = _number(
        queue.get("oldest_message_age_seconds"),
        "queue.oldest_message_age_seconds",
        minimum=0,
    )

    values = {
        "availability": (eligible - failed) / eligible * 100,
        "error_rate": failed / eligible * 100,
        "p95_latency": percentile(latencies, 95),
        "queue_lag": queue_lag,
        "event_freshness": freshness,
        "event_completeness": completeness,
    }

    incidents = []
    for indicator, threshold_name, direction, unit, severity, action in CHECKS:
        value, limit = values[indicator], limits[threshold_name]
        breached = value < limit if direction == "min" else value > limit
        if breached:
            incidents.append({
                "indicator": indicator,
                "severity": severity,
                "measured_value": round(value, 2) if isinstance(value, float) else value,
                "threshold": limit,
                "unit": unit,
                "summary": f"{indicator.replace('_', ' ')} breached its threshold",
                "recommended_action": action,
            })

    return {
        "platform": data.get("platform", "synthetic-threat-intelligence-platform"),
        "status": "DEGRADED" if incidents else "HEALTHY",
        "metrics": {
            "availability_percent": round(values["availability"], 2),
            "error_rate_percent": round(values["error_rate"], 2),
            "eligible_request_count": eligible,
            "excluded_4xx_request_count": excluded_4xx,
            "p95_latency_ms": values["p95_latency"],
            "queue_oldest_message_age_seconds": queue_lag,
            "event_freshness_percent": round(freshness, 2),
            "event_completeness_percent": round(completeness, 2),
        },
        "incidents": incidents,
        "incident_count": len(incidents),
        "notes": [
            "Synthetic demonstration only; no live services or external systems are queried.",
            "Availability counts 2xx/3xx as success and 5xx as failure; 4xx caller errors are excluded.",
            "Latency uses all supplied requests; the sample must represent the same observation window.",
            "Freshness is calculated from the supplied event-age sample; completeness uses received and processed counts.",
            "P95 uses the nearest-rank method; small samples illustrate the calculation and are not production-grade estimates.",
            "This snapshot analyser does not calculate rolling-window SLO compliance or error-budget burn rate.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input telemetry JSON")
    parser.add_argument("--output", help="Optional path for the JSON summary")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        rendered = json.dumps(analyse(data), indent=2)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"ERROR: {error}\n")


if __name__ == "__main__":
    main()
