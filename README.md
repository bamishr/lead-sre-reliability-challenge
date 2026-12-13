# Lead SRE Challenge — Reliability Demo

This repository addresses the fictional **Threat Intelligence Processing Platform** in the Lloyds challenge. The Python demo implements **Task 2, Option B** using synthetic telemetry. It has no third-party dependencies and makes no cloud calls.

## Architecture

```mermaid
flowchart LR
  A[Threat feeds] --> B[Ingestion API]
  B --> C[Event queue]
  C --> D[Processing workers]
  D --> E[Cloud object storage]
  E --> F[Downstream API]
  B -. metrics / logs / traces .-> G[Observability]
  C -. queue lag / age .-> G
  D -. freshness / completeness .-> G
  F -. availability / latency .-> G
  G --> H[ SLO alerts and incident response ]
  I[CI/CD] --> B
  I --> D
```

The critical user journey is: **ingest → queue → process → persist → expose**. A healthy API alone does not prove that threat events are fresh or complete.

## Run the demo

Requires Python 3.10+.

```bash
python src/telemetry_analyser.py --input sample-data/telemetry.json --output sample-output/incident-summary.json
python -m unittest discover -s tests -v
```

The script prints a JSON summary and optionally writes it to the output file. It uses only the Python standard library.

## What it measures

- **Availability:** successful API requests / total API requests.
- **Error rate:** failed API requests / total API requests.
- **P95 latency:** nearest-rank 95th percentile of supplied request latencies.
- **Queue lag:** age in seconds of the oldest queued event.
- **Freshness:** events processed within the configured age threshold / observed events.
- **Completeness:** processed events / received events.

Thresholds are configurable in the input JSON. Breaches create structured incidents with severity, affected service, measured value and suggested action.

## Assumptions and limits

- All input data is synthetic; it does not represent Lloyds or a live service.
- The sample uses request-level API outcomes and a small set of event ages. Production SLIs need agreed eligibility rules, durable event IDs, source acknowledgements and reconciliation.
- P95 is calculated from the supplied sample; production latency should use a sufficiently large, correctly filtered time window.
- Queue lag is a snapshot, not a trend. Alert on sustained lag and oldest-message age in production.
- The demo detects threshold breaches; it is not connected to Kubernetes, a queue, cloud storage, Datadog or a paging system.

## Challenge deliverables

- **Task 1:** [Reliability assessment](assessment/reliability-assessment.md)
- **Task 2:** [Python analyser](src/telemetry_analyser.py), [sample telemetry](sample-data/telemetry.json), [sample output](sample-output/incident-summary.json), [tests](tests/test_telemetry_analyser.py)
- **Task 3:** [90-day roadmap](roadmap/90-day-roadmap.md)
- **AI assistance disclosure:** [AI-ASSISTANCE.md](AI-ASSISTANCE.md)

