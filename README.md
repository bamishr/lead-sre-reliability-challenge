# Production Under Pressure — Lead SRE Challenge

A small, dependency-free Python implementation of **Option B: Observability and automation**, plus the written assessment and 90-day roadmap.

This repository addresses the fictional Threat Intelligence Processing Platform in the candidate brief. All telemetry is synthetic. No live systems, credentials, paid cloud services or employer-confidential material are used.

## Challenge deliverables

| Brief requirement | Repository location |
|---|---|
| Task 1 — reliability assessment (up to 2 pages) | [assessment/reliability-assessment.md](assessment/reliability-assessment.md) |
| Task 2 — Python telemetry analyser, sample input/output | [src/telemetry_analyser.py](src/telemetry_analyser.py), [sample-data/telemetry.json](sample-data/telemetry.json), [sample-output/incident-summary.json](sample-output/incident-summary.json) |
| Task 2 — assumptions, tests, limitations | This README and [tests/test_telemetry_analyser.py](tests/test_telemetry_analyser.py) |
| Task 3 — 90-day roadmap (up to 1 page) | [roadmap/90-day-roadmap.md](roadmap/90-day-roadmap.md) |
| AI assistance disclosure | [AI-ASSISTANCE.md](AI-ASSISTANCE.md) |

## Run

Requires Python 3.10 or newer. The implementation uses only the Python standard library.

```bash
python src/telemetry_analyser.py --input sample-data/telemetry.json --output sample-output/incident-summary.json
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

No cloud account or external service is required.

## Input contract

The input is a JSON object with a `service` name and a non-empty `samples` array. Each sample represents one observation window and contains:

- `timestamp`: ISO-8601 timestamp (UTC recommended).
- `requests_total` and `requests_successful`: request counts for the window.
- `latency_ms`: observed request latencies in milliseconds.
- `events_expected` and `events_processed`: event counts for the same cohort/window.
- `oldest_event_age_seconds`: age of the oldest unprocessed event.

The analyser validates the input, aggregates counts across windows, calculates availability and event completeness, calculates P50/P95/P99 from the supplied latency observations, checks the configured thresholds and emits a structured incident summary.

## SLI/SLO assumptions

The thresholds are illustrative starting points, not values supplied by the fictional brief:

| Indicator | Illustrative objective | Measurement |
|---|---:|---|
| Request availability | 99.9% | Successful requests / total requests |
| Event completeness | 99.0% | Processed expected events / expected events |
| Event freshness | 95% of windows <= 300 seconds | Windows within freshness threshold / all windows |
| Request latency | P95 <= 1,000 ms | Nearest-rank percentile over supplied observations |

Availability and completeness are weighted by counts, not averaged across windows. Freshness is evaluated per observation window. Latency percentiles are calculated from the individual latency observations provided; this is appropriate for this synthetic sample, but a production implementation should use histogram buckets or mergeable sketches rather than averaging percentiles.

The sample data deliberately contains degradation. The resulting output should report an availability breach, freshness/completeness signals and a prioritised incident summary.

## Design choices

- **Small and inspectable:** one command-line program, standard library only.
- **Fail clearly:** malformed or inconsistent telemetry produces a non-zero exit rather than a misleading green result.
- **Actionable output:** the JSON output includes measured values, threshold breaches, severity and recommended first actions.
- **No automatic remediation:** detection and incident summarisation are separated from any change execution. Production remediation should require explicit policy, authorisation, idempotency, audit logging and (for risky actions) human approval.
- **No false precision:** the sample is illustrative; production SLOs must be agreed with service owners and security consumers.

## Limitations and next steps

1. The sample uses pre-aggregated windows and a small raw latency list; production telemetry should come from OpenTelemetry metrics/traces and durable event/queue instrumentation.
2. The analyser does not infer causal relationships or correlate traces across services.
3. It does not page an on-call system or execute remediation.
4. The freshness measure is based on the oldest outstanding event reported per window. A production pipeline should also measure event age end-to-end using event creation and processing timestamps, partitioned by source and priority.
5. Completeness requires a trustworthy denominator. Expected-event counts should be derived from source acknowledgements, sequence numbers or reconciliation controls, not guessed from processed volume.

## Suggested review order

1. Read the [reliability assessment](assessment/reliability-assessment.md).
2. Run the analyser and inspect its [sample output](sample-output/incident-summary.json).
3. Review the tests and failure handling.
4. Read the [90-day roadmap](roadmap/90-day-roadmap.md).

## Repository safety

All names, data and scenarios are fictional. Do not add confidential information, production identifiers, secrets or real customer/security telemetry.
