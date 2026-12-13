# Lead SRE Challenge

This repository is my response to a fictional Threat Intelligence Processing Platform reliability exercise. For Task 2, I selected Option B: a small Python telemetry analyser.

## Platform flow

```mermaid
flowchart LR
  A[Threat feeds] --> B[Ingestion API] --> C[Queue] --> D[Workers] --> E[Object storage] --> F[Downstream API]
  B -. telemetry .-> G[Monitoring]
  C -. telemetry .-> G
  D -. telemetry .-> G
  F -. telemetry .-> G
  G --> H[Alerts and incident response]
```

API availability alone is insufficient. Events must also be processed on time and without gaps.

## Run locally

Requires Python 3.10 or later. No third-party packages are required.

```bash
python src/telemetry_analyser.py --input sample-data/telemetry.json --output sample-output/incident-summary.json
python -m unittest discover -s tests -v
```

The analyser prints a JSON summary and exits with code 2 for invalid input. The sample input intentionally represents a degraded snapshot.

## What is measured

| Measure | Calculation in this demonstration |
|---|---|
| Availability | 2xx/3xx responses divided by eligible 2xx/3xx/5xx responses |
| Error rate | 5xx responses divided by eligible responses |
| P95 latency | Nearest-rank percentile of supplied request latencies |
| Queue lag | Age of the oldest queued message |
| Event freshness | Sampled events within the configured age limit |
| Event completeness | Processed event count divided by received event count |

HTTP 4xx responses are excluded from availability and error-rate calculations because they normally represent caller errors. Latency includes all supplied requests. The observation window and request eligibility rules must be consistent when using real telemetry.

## Design decisions and limitations

- The input is a synthetic point-in-time snapshot, not a live monitoring integration.
- Freshness uses a sample of event ages; completeness uses aggregate counts. They are separate indicators and do not prove event-by-event reconciliation.
- A production completeness SLI should use stable event IDs or source acknowledgements and a defined cohort/window.
- The nearest-rank P95 is easy to explain and test. A small sample is illustrative, not statistically representative.
- This tool detects threshold breaches in one snapshot. It does not calculate rolling-window SLO compliance, error-budget burn rate, alert persistence or deduplication.
- Thresholds are exercise assumptions and should be agreed with Product, Security and service owners before production use.

## Challenge deliverables

- [Task 1 — Reliability assessment](assessment/reliability-assessment.md)
- [Task 2 — Python analyser](src/telemetry_analyser.py), [sample input](sample-data/telemetry.json), [sample output](sample-output/incident-summary.json) and [tests](tests/test_telemetry_analyser.py)
- [Alerting strategy](docs/alerting-strategy.md)
- [Incident exercise](docs/incident-exercise.md)
- [Task 3 — 90-day roadmap](roadmap/90-day-roadmap.md)
- [AI assistance note](AI-ASSISTANCE.md)
