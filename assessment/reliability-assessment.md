# Task 1 — Reliability assessment

## Current position and risks

The exercise brief states 99.5% availability against a 99.9% target and a mean recovery time of 75 minutes. It also identifies limited end-to-end visibility, disruptive releases, manual recovery, around 30% engineering toil and unclear Development/SRE ownership.

For a threat-intelligence platform, an HTTP 200 response is not enough. Events may still be delayed, lost or processed incorrectly. That creates a risk that security teams act on stale or incomplete information.

The main risks are:

- **Missing or late events:** decisions are based on incomplete or old intelligence.
- **Queue or worker failure:** backlog grows while the API appears healthy.
- **Unsafe releases:** a schema or application change interrupts ingestion or processing.
- **Slow recovery:** manual diagnosis and recovery extend impact.
- **Unclear ownership:** issues move between teams and corrective actions are missed.
- **High toil:** routine operational work displaces prevention.

## SLIs and proposed SLOs

These are starting objectives for discussion, not claims about an existing production service.

| SLI | Initial objective | Measurement |
|---|---:|---|
| API availability | 99.9% over 30 days | Eligible successful requests / eligible requests |
| Event freshness | 95% within 5 minutes | Eligible events available downstream within 5 minutes of creation |
| Event completeness | At least 99% | Eligible event IDs confirmed downstream / eligible event IDs received |
| Critical API latency | P95 under 1 second | Latency of eligible API requests |

For API availability, count 2xx/3xx as successful and 5xx/timeouts as failures. Exclude 4xx caller errors unless a specific 4xx class represents a service-side defect. Define treatment of retries, health checks, cancelled requests and maintenance before measuring the SLI.

Freshness needs a consistent start and end timestamp. Completeness needs stable event IDs, a defined cohort and enough time for legitimate processing delay before declaring an event missing. A count-only comparison is a useful early signal, not proof that the same events were processed.

## Error budget and policy

For a 30-day period there are 43,200 minutes. A 99.9% availability objective permits 0.1% unavailability:

- Allowed unavailable time: 43,200 × 0.001 = **43.2 minutes**.
- At 99.5% availability, unavailable time is 43,200 × 0.005 = **216 minutes**.
- This is **172.8 minutes over** the 99.9% budget for that period.

The same budget can be expressed as 0.1% of eligible requests for a request-based SLI. Do not mix a time-based numerator with a request-based denominator.

Policy: review budget consumption weekly. A fast burn that threatens the remaining monthly budget should page the on-call team; slower sustained burn should create an owned ticket. If the budget is exhausted, pause non-essential risky releases and prioritise reliability work. Emergency security fixes may proceed through an agreed risk review and enhanced monitoring. Resume normal release risk only after the service is back within policy and owners agree the corrective actions.

Freshness and completeness need their own event-based objectives and burn calculations; API availability must not hide data-pipeline failure.

## Monitoring and incident response

Instrument the full path: ingestion API, queue, workers, storage and downstream API.

- **Metrics:** request rate, eligible errors, latency, queue depth and oldest-message age, processing rate, retries, dead-letter count, freshness and reconciliation gaps.
- **Logs:** structured records with trace ID, event ID, source and processing outcome. Do not log secrets or sensitive event payloads.
- **Traces:** propagate context through API and worker stages. Measure queue wait separately from processing and storage time.
- **Alerts:** page on user-impacting availability or sustained freshness/completeness breaches. Each page needs an owner, impact statement and runbook. Send early capacity warnings to a ticket rather than paging.

During an incident, assign an incident lead and technical lead. Restore the data path safely: roll back a bad release, pause a faulty consumer or reduce non-critical work. Preserve messages. Replay only after ordering, idempotency and duplicate handling are understood. Confirm recovery through event reconciliation and freshness, not pod health alone.

## Improvements in priority order

1. **Make data health visible.** Agree event identity, freshness boundaries and ownership across source and consumer teams.
2. **Make releases safer.** Use readiness checks, progressive rollout and rollback based on service-level signals.
3. **Make recovery repeatable.** Rehearse recovery and replay procedures. Automate frequent, low-risk tasks only after they are understood and tested.
4. **Clarify service ownership.** Publish owners, escalation paths and operational responsibilities across Development, SRE, data and Security teams.

Track availability, freshness, completeness, MTTR, change failure rate, repeat incidents and toil. Review operational risks weekly and reliability outcomes monthly.
