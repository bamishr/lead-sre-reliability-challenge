# Task 1 | Diagnose and improve reliability

## 1. Platform risks and security impact

The exercise describes a fictional threat-intelligence platform that ingests security events, processes them asynchronously and exposes the resulting intelligence to downstream consumers. Its stated baseline is 99.5% availability against a 99.9% target, 75-minute mean recovery time, limited end-to-end observability, disruptive releases, manual recovery and approximately 30% engineering toil.

The key risk is not simply that an API becomes unavailable. The platform may accept events while failing to process or deliver them correctly. Security teams could then make decisions using stale, incomplete or incorrect intelligence.

| Reliability risk | Likely security outcome |
|---|---|
| Events lost or delayed in queues/workers | Threat indicators reach analysts or controls late or not at all |
| Processing or schema defect | Incorrect or incomplete intelligence is distributed |
| Downstream storage/API failure | Consumers cannot access current intelligence |
| Unsafe release or weak rollback | Ingestion/processing is interrupted during a change |
| Manual recovery and unclear ownership | Longer exposure window and delayed restoration |

## 2. Proposed SLIs, SLOs and error budget

These are initial proposals for agreement with Security, product and engineering owners, not existing production targets.

| SLI | Initial SLO | Measurement |
|---|---:|---|
| API availability | 99.9% over 30 days | Eligible successful requests / eligible requests |
| Event freshness | 95% within 5 minutes | Eligible events available to consumers within 5 minutes of receipt |
| Event completeness | At least 99% | Eligible event IDs confirmed downstream / eligible event IDs received |
| Critical API latency | P95 below 1 second | Eligible request latency |

Define the denominator and exclusions before reporting: count service-side 5xx/timeouts as failures; normally exclude caller 4xx errors. For freshness, record event-received and downstream-available timestamps and measure the difference. For completeness, reconcile stable event IDs over a defined cohort after an agreed processing grace period. Counts alone cannot prove that the same events arrived.

A 99.9% availability SLO over 30 days allows 43.2 minutes of unavailability (43,200 × 0.001). The stated 99.5% baseline represents 216 minutes, or 172.8 minutes beyond that budget. Track request-based budgets separately from time-based budgets. Freshness and completeness need their own event-based objectives; a healthy API must not mask a failing pipeline.

Review budget burn weekly. Page on fast burn with confirmed impact; create an owned ticket for slower sustained burn. When a budget is exhausted, pause non-essential risky releases and prioritise reliability work. Allow urgent security fixes through an explicit risk review and enhanced monitoring.

## 3. Observability and actionable alerting

Instrument the complete event path. Propagate a correlation/trace ID across ingestion, queue, worker, storage and downstream delivery.

```mermaid
flowchart LR
  A[Threat feeds] --> B[Ingestion API] --> C[Message queue]
  C --> D[Kubernetes workers] --> E[Storage] --> F[Downstream API]
  B -. telemetry .-> G[Metrics, logs and traces]
  C -. telemetry .-> G
  D -. telemetry .-> G
  E -. telemetry .-> G
  F -. telemetry .-> G
  G --> H[Dashboards and actionable alerts]
  H --> I[On-call and incident response]
```

- **Metrics:** request rate/errors/latency; queue depth and oldest-message age; worker throughput, retries and dead-letter growth; event freshness and ID reconciliation gaps.
- **Logs:** structured records containing timestamp, event ID, trace ID, component and processing outcome. Do not log credentials or sensitive threat payloads.
- **Traces:** follow an event across services; separate queue wait, processing and storage time to locate bottlenecks.
- **Alerts:** page for fast availability-budget burn, sustained freshness breach, or completeness below target after its grace period. For example, alert when oldest-message age exceeds five minutes for ten minutes, subject to validation against normal traffic. Route warnings such as early capacity pressure to an owned ticket.

Every page must state user/security impact, owning team, severity, runbook and escalation path. Apply traffic floors, deduplicate correlated symptoms and review false positives and missed incidents monthly.

## 4. Toil, recovery and prevention

Reduce toil by automating repeatable, low-risk checks and evidence collection first: service health, queue age, failed-message summaries and deployment/change context. Keep destructive actions, bulk replay and security-impacting decisions behind human approval until safeguards are proven. Assign clear service ownership across Development, SRE, data-pipeline and Security teams.

During an incident, name an incident lead and technical lead. Check the change timeline, queue age, worker errors, dependencies and traces. Prefer reversible mitigation: roll back a faulty release or pause an unhealthy consumer while preserving queued events. Do not purge or blindly replay messages. Verify idempotency, ordering and duplicate handling; test replay on a small batch first. Declare recovery only when event IDs reconcile, freshness returns to target and dead-letter growth stops—not merely when pods are healthy.

Run a blameless review for significant incidents. Record contributing causes, detection gaps and actions with owners and due dates; track repeat incidents and completion.

## 5. Priority engineering changes

1. **Define data-health SLIs and ownership first.** Agree event identity, freshness boundaries, completeness grace period and service owners. This makes security impact measurable.
2. **Close observability gaps.** Add end-to-end metrics, structured logs, distributed traces and SLO-based alerts. This reduces time to detect and diagnose.
3. **Make releases and recovery safer.** Use readiness checks, progressive delivery, service-signal rollback and rehearsed, guarded replay. This limits change-related impact and recovery risk.

Measure progress through availability, freshness, completeness, MTTR, change failure rate, repeat incidents and toil. Review operational risks weekly and SLO/reliability trends monthly.
