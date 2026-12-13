# Task 1 — Reliability assessment

## Context and assumptions

The fictional platform ingests security telemetry, processes events and supplies intelligence to downstream security teams. The brief reports 99.5% availability against a 99.9% target, 75-minute mean recovery time, infrastructure metrics but limited end-to-end visibility, disruptive releases, approximately 30% operational toil, predominantly manual recovery and unclear Development/SRE responsibilities.

I assume that delayed or missing events can reduce the timeliness and completeness of threat intelligence, even when the API remains reachable. I would validate the critical user journeys, event sources, downstream consumers, business impact of stale intelligence and current measurement coverage with product and security stakeholders before baselining objectives.

## Main risks and security impact

1. **Silent ingestion or processing gaps.** An API can be healthy while messages are delayed, duplicated or dropped. Security teams may receive incomplete or stale intelligence and make decisions using an outdated picture.
2. **Queue backlog and uneven consumption.** Consumer failures, poison messages, partition skew or downstream throttling can increase event age. A single aggregate queue-depth metric may hide a failing partition or priority stream.
3. **Release-related disruption.** Changes can introduce errors, schema incompatibility or processing regressions. Without progressive delivery and fast rollback, a release can interrupt time-sensitive intelligence flows.
4. **Slow, manual recovery.** A 75-minute mean recovery time increases the duration of degraded detection and increases the chance of repeated operator error.
5. **Fragmented observability and ownership.** Infrastructure-only dashboards do not show whether the security outcome is being delivered. Unclear ownership delays diagnosis, escalation and durable fixes.
6. **High toil.** At approximately 30% of engineering time, repetitive operational work displaces resilience engineering, testing and capacity improvements.

## SLIs, SLOs and error budgets

SLOs should be agreed with service owners and security consumers, measured on user-visible outcomes and reviewed against data quality. Proposed initial objectives below are hypotheses for validation, not facts from the brief.

| SLI | Initial SLO proposal | Why it matters |
|---|---:|---|
| API availability | 99.9% successful eligible requests over 30 days | Downstream teams can retrieve intelligence |
| Event freshness | 95% of eligible events processed within 5 minutes | Intelligence remains timely |
| Event completeness | >= 99.0% of acknowledged eligible source events processed within the agreed reconciliation window | Missing telemetry is visible |
| API latency | P95 <= 1 second for critical read APIs | Consumers receive results within a useful time |
| Recovery | Reduce MTTR from 75 minutes; establish a validated baseline and staged target | Limits duration of degraded security outcomes |

Availability is successful eligible requests divided by total eligible requests. Exclude only agreed client errors and planned exclusions; do not hide dependency or platform failures. Freshness should use event creation time and successful downstream availability time, segmented by source and priority. Completeness needs a reliable denominator such as source acknowledgements, sequence numbers or event IDs, reconciled against processed and dead-lettered events. Track duplicates separately.

Use a rolling 30-day error budget derived from each SLO. A 99.9% availability objective permits 0.1% eligible request failure over the window. When budget consumption accelerates, first investigate and apply proportionate release safeguards; when exhausted, agree a temporary focus on reliability work with product leadership rather than applying an automatic blanket freeze. Pair availability with freshness and completeness so a reachable but stale pipeline cannot appear healthy.

## Observability and alerting

- **Metrics:** request rate, errors and latency by endpoint; consumer lag and oldest message age by queue/partition; processing throughput; retry and dead-letter rates; event age and reconciliation gaps; saturation (CPU, memory, disk, connection pools) and dependency health.
- **Logs:** structured, correlated logs with trace ID, event ID, source, processing stage and outcome. Avoid sensitive payloads and secrets; apply retention and access controls.
- **Traces:** propagate W3C trace context across API, queue producer/consumer and downstream calls. Use span links where asynchronous processing crosses trace boundaries. Instrument queue wait, processing and downstream persistence separately.
- **Dashboards:** service-level view for security consumers and leadership; operational drill-down for on-call engineers; deployment and dependency overlays.
- **Alerts:** page on user-impacting SLO burn or sustained freshness/completeness breaches, not every transient infrastructure threshold. Use multi-window burn-rate alerts, deduplication, clear ownership, runbook links and explicit action. Route lower-severity capacity trends to tickets.

## Recovery, toil and prevention

Establish incident command, technical lead and communications roles. Prioritise restoring the security data flow safely: rollback a suspect release, shed non-critical work or pause a faulty consumer where this protects data integrity. Preserve messages, use dead-letter queues and replay only after idempotency and ordering are understood. Validate recovery using reconciliation counts and event freshness, not only pod health.

Automate repeatable, low-risk operational tasks with tested runbooks and guardrails. Add deployment health checks, progressive rollout, automatic rollback on defined service-level signals, backward-compatible schema changes, load/failure testing and game days. Every significant incident should produce a blameless review with owners and due dates; track whether corrective actions actually reduce recurrence.

## Prioritised engineering changes

1. **Establish outcome SLIs and end-to-end telemetry.** Instrument event age/completeness and trace a representative event through ingestion, queue, processing and delivery. This closes the largest blind spot. Dependency: source and consumer teams must agree event identity and denominator.
2. **Make releases and recovery safer.** Add readiness checks, canary or progressive rollout, automated rollback gates and documented replay/recovery procedures. Trade-off: slightly slower releases and investment in test environments in exchange for lower change risk.
3. **Reduce toil and clarify ownership.** Publish service ownership and escalation paths, standardise runbooks and automate the highest-frequency manual tasks. Trade-off: teams must reserve capacity for reliability work rather than treating it as optional.

Measure progress through SLO attainment and burn, event freshness/completeness, MTTR, change failure rate, repeat incidents and toil hours. Review weekly with engineering and monthly with product/security stakeholders.