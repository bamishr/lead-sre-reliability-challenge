# Task 1 — Reliability assessment

## Context and assumptions

The challenge describes a fictional threat-intelligence platform with 99.5% availability against a 99.9% target, 75-minute mean recovery time, limited end-to-end visibility, disruptive releases, approximately 30% engineering toil, manual recovery and unclear Development/SRE responsibilities. Delayed or missing events can make security intelligence stale or incomplete even when APIs remain reachable. Proposed SLOs are hypotheses to validate with service and security owners.

## Key risks and impact

1. **Silent data gaps or stale events:** security teams may act on incomplete or outdated intelligence. Measure event freshness and completeness, not API availability alone.
2. **Queue backlog and downstream failure:** retries, poison messages, partition skew or throttling can delay processing. Monitor oldest-event age, consumer lag and dead-letter volume by source/priority.
3. **Risky releases:** schema or application changes can interrupt ingestion. Use progressive delivery, health gates and fast rollback.
4. **Slow manual recovery:** 75-minute MTTR prolongs degraded security outcomes and increases operator error.
5. **Fragmented ownership and observability:** infrastructure health does not prove the end-to-end security outcome. Define service ownership and trace critical journeys.
6. **High toil:** 30% operational effort limits time for prevention, testing and resilience improvements.

## SLIs, SLOs and error budget

| SLI | Initial proposal | Measurement |
|---|---:|---|
| API availability | 99.9% over 30 days | Successful eligible requests / total eligible requests |
| Event freshness | 95% within 5 minutes | Event creation to successful downstream availability |
| Event completeness | At least 99% within agreed reconciliation window | Acknowledged eligible source events processed / acknowledged eligible events |
| Critical API latency | P95 at or below 1 second | Request latency distribution |

These are proposed starting points, not facts in the brief. Agree exclusions explicitly. Use source acknowledgements, sequence numbers or event IDs for a trustworthy completeness denominator; track duplicates separately. Pair availability with freshness and completeness so a reachable but stale pipeline cannot appear healthy.

Use a rolling 30-day error budget. A 99.9% availability objective allows 0.1% eligible request failure. Alert on multi-window burn rates and sustained freshness/completeness breaches. When budget burn is high, prioritise mitigation and safer change; when exhausted, agree a time-bound reliability focus with product leadership rather than imposing an automatic blanket freeze.

## Observability and alerting

- **Metrics:** request rate/errors/latency; queue lag and oldest-event age; processing throughput; retries/dead letters; event reconciliation gaps; CPU, memory, disk and dependency saturation.
- **Logs:** structured, correlated records with trace ID, event ID, source, processing stage and outcome. Exclude secrets and sensitive payloads; restrict access and retention.
- **Traces:** propagate trace context across API, queue producer/consumer and downstream calls. Measure queue wait, processing and persistence separately; use span links for asynchronous boundaries where appropriate.
- **Dashboards:** one service-level view for product/security stakeholders and operational drill-down for on-call teams.
- **Alerts:** page on user-impacting SLO burn and sustained data freshness/completeness breaches. Deduplicate, assign an owner, link a runbook and state the action. Route low-risk capacity trends to tickets.

## Recovery, toil and prevention

During incidents, assign incident commander, technical lead and communications owner. Restore the critical data path safely: rollback a suspect release, pause a faulty consumer or shed non-critical work where appropriate. Preserve messages; replay only after ordering and idempotency are understood. Confirm recovery with reconciliation and event freshness, not pod health alone.

Automate repeatable low-risk tasks using tested runbooks. Add readiness-based deployment gates, progressive rollout, rollback on defined service-level signals, backward-compatible schema changes, load/failure testing and game days. Review significant incidents without blame; assign corrective actions and verify that recurrence falls.

## Prioritised changes

1. **Instrument end-to-end event outcomes:** agree event identity/denominator and add freshness/completeness SLIs and trace propagation. Dependency: source and consumer teams.
2. **Improve release and recovery safety:** canary/progressive rollout, service-level rollback gates and rehearsed replay procedures. Trade-off: added pipeline work and potentially slower releases for reduced blast radius.
3. **Reduce toil and clarify ownership:** publish service ownership/escalation paths, standardise runbooks and automate the highest-frequency tasks. Trade-off: reserve engineering capacity for reliability.

Measure SLO attainment/burn, freshness, completeness, MTTR, change failure rate, repeat incidents and toil hours. Review operational risks weekly and outcomes monthly.
