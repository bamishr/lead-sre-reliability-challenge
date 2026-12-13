# Lead SRE Challenge

This repo contains my response to the fictional Threat Intelligence Processing Platform scenario. For Task 2, I chose Option B: a small Python tool that checks sample service telemetry and reports reliability issues.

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

The important measure is not just whether the API responds. Threat events must also be processed on time and without gaps.

## Run

Python 3.10 or later. No extra packages are needed.

```bash
python src/telemetry_analyser.py --input sample-data/telemetry.json --output sample-output/incident-summary.json
python -m unittest discover -s tests -v
```

## What the script checks

- API availability and error rate
- P95 request latency
- Age of the oldest queued message
- Percentage of events processed within the freshness limit
- Event completeness: processed events compared with received events

Limits are in the sample JSON. When a limit is breached, the script adds an incident with the measured value and a suggested first action.

## Assumptions and limitations

The data is made up for this exercise. The script reads a snapshot; it does not connect to Kubernetes, a queue, cloud services or a monitoring platform.

For a production implementation, I would agree the SLI definitions with service owners first. In particular, completeness needs reliable event IDs or source acknowledgements, and freshness needs a clear start and end point. The sample is deliberately small, so its P95 is only an example of the calculation.

## Challenge files

- [Task 1 — Reliability assessment](assessment/reliability-assessment.md)
- [Task 2 — Python analyser](src/telemetry_analyser.py), [sample input](sample-data/telemetry.json), [sample output](sample-output/incident-summary.json) and [tests](tests/test_telemetry_analyser.py)
- [Task 3 — 90-day roadmap](roadmap/90-day-roadmap.md)
- [AI assistance note](AI-ASSISTANCE.md)
