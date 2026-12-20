#!/usr/bin/env python3
"""Analyse synthetic telemetry for a threat-intelligence processing platform."""
import argparse
import json
import math
from pathlib import Path


def _number(value, name, *, minimum=None, maximum=None):
    """Return a finite numeric value, rejecting booleans and invalid ranges."""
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
    checked = [_number(value, "percentile sample value", minimum=0) for value in values]
    ordered = sorted(checked)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


def analyse(data):
    """Analyse one telemetry snapshot and return metrics plus threshold breaches.

    HTTP 4xx responses are excluded from the availability/error-rate denominator
    because they normally represent caller errors. 2xx/3xx are successful and
    5xx are service failures. Latency uses all supplied requests.
    """
    data = _mapping(data, "input")
    requests = data.get("api_requests")
    if not isinstance(requests, list) or not requests:
        raise ValueError("api_requests must be a non-empty list")

    eligible = 0
    failed = 0
    latencies = []
    for index, raw_request in enumerate(requests):
        request = _mapping(raw_request, f"api_requests[{index}]")
        status = request.get("status_code")
        if isinstance(status, bool) or not isinstance(status, int) or not 100 <= status <= 599:
            raise ValueError(f"api_requests[{index}].status_code must be an HTTP status code from 100 to 599")
        latency = _number(request.get("latency_ms"), f"api_requests[{index}].latency_ms", minimum=0)
        latencies.append(latency)
        if 200 <= status <= 399:
            eligible += 1
        elif 500 <= status <= 599:
            eligible += 1
            failed += 1
        # 1xx and 4xx are excluded from the availability denominator.

    if eligible == 0:
        raise ValueError("api_requests must contain at least one eligible 2xx/3xx/5xx response")

    successful = eligible - failed
    availability = successful / eligible * 100
    error_rate = failed / eligible * 100
    p95 = percentile(latencies, 95)

    events = _mapping(data.get("events", {}), "events")
    received = events.get("received")
    processed = events.get("processed")
    for name, value in (("events.received", received), ("events.processed", processed)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{name} must be an integer")
    if received <= 0 or processed < 0 or processed > received:
        raise ValueError("events requires received > 0 and 0 <= processed <= received")

    thresholds = _mapping(data.get("thresholds", {}), "thresholds")
    freshness_limit = _number(
        thresholds.get("freshness_limit_seconds", 300),
        "thresholds.freshness_limit_seconds",
        minimum=0,
    )
    event_ages = events.get("ages_seconds")
    if not isinstance(event_ages, list) or not event_ages:
        raise ValueError("events.ages_seconds must be a non-empty list")
    checked_ages = [
        _number(age, f"events.ages_seconds[{index}]", minimum=0)
        for index, age in enumerate(event_ages)
    ]
    fresh_count = sum(1 for age in checked_ages if age <= freshness_limit)
    freshness = fresh_count / len(checked_ages) * 100
    completeness = processed / received * 100

    queue = _mapping(data.get("queue", {}), "queue")
    queue_lag = _number(
        queue.get("oldest_message_age_seconds"),
        "queue.oldest_message_age_seconds",
        minimum=0,
    )

    limits = {
        "availability_min_percent": _number(thresholds.get("availability_min_percent", 99.9), "availability_min_percent", minimum=0, maximum=100),
        "error_rate_max_percent": _number(thresholds.get("error_rate_max_percent", 1.0), "error_rate_max_percent", minimum=0, maximum=100),
        "p95_latency_max_ms": _number(thresholds.get("p95_latency_max_ms", 1000), "p95_latency_max_ms", minimum=0),
        "queue_lag_max_seconds": _number(thresholds.get("queue_lag_max_seconds", 300), "queue_lag_max_seconds", minimum=0),
        "freshness_min_percent": _number(thresholds.get("freshness_min_percent", 95.0), "freshness_min_percent", minimum=0, maximum=100),
        "completeness_min_percent": _number(thresholds.get("completeness_min_percent", 99.0), "completeness_min_percent", minimum=0, maximum=100),
    }

    metrics = {
        "availability_percent": round(availability, 2),
        "error_rate_percent": round(error_rate, 2),
        "eligible_request_count": eligible,
        "excluded_4xx_request_count": sum(
            1 for request in requests if 400 <= request["status_code"] <= 499
        ),
        "p95_latency_ms": p95,
        "queue_oldest_message_age_seconds": queue_lag,
        "event_freshness_percent": round(freshness, 2),
        "event_completeness_percent": round(completeness, 2),
    }

    checks = [
        ("availability", availability, limits["availability_min_percent"], "min", "%", "critical", "Investigate API and dependency failures; compare against recent deployments."),
        ("error_rate", error_rate, limits["error_rate_max_percent"], "max", "%", "high", "Inspect failing requests and downstream dependencies."),
        ("p95_latency", p95, limits["p95_latency_max_ms"], "max", "ms", "high", "Trace slow requests and check saturation."),
        ("queue_lag", queue_lag, limits["queue_lag_max_seconds"], "max", "seconds", "high", "Check consumer health, throughput and poison messages."),
        ("event_freshness", freshness, limits["freshness_min_percent"], "min", "%", "high", "Check queue age, worker throughput and downstream processing delay."),
        ("event_completeness", completeness, limits["completeness_min_percent"], "min", "%", "critical", "Reconcile source acknowledgements against processed event IDs before replay."),
    ]

    incidents = []
    for name, value, limit, direction, unit, severity, action in checks:
        breached = value < limit if direction == "min" else value > limit
        if breached:
            incidents.append({
                "indicator": name,
                "severity": severity,
                "measured_value": round(value, 2) if isinstance(value, float) else value,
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
            "Availability counts 2xx/3xx as success and 5xx as failure; 4xx caller errors are excluded.",
            "Latency uses all supplied requests; the sample must represent the same observation window.",
            "Freshness is calculated from the supplied event-age sample; completeness uses received and processed counts.",
            "P95 uses the nearest-rank method; small samples illustrate the calculation and are not production-grade estimates.",
            "This snapshot analyser does not calculate rolling-window SLO compliance or error-budget burn rate."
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
