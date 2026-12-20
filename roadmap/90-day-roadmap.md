# Agent Workflow Reliability — 90-day roadmap

The first month is for understanding and measuring the workflow. I would not promise percentage improvements before a trustworthy baseline exists.

| Period | Work | Who needs to be involved | Evidence of progress |
|---|---|---|---|
| Days 1–30 | Map the request-to-verification path across Watchy, Scout, approval, Patchy and downstream services. Agree owners. Add correlated metrics, logs and traces. Baseline availability, end-to-end latency, handoff delay, MTTR and toil. | SRE, agent/application developers, Platform, Security and service owners | Agreed SLIs, dependency map and dashboard showing where time and failures occur |
| Days 31–60 | Add SLO-based alerts, bounded timeouts/retries, queue-age and stalled-handoff alerts, idempotency checks and tested runbooks. | Development and Platform implement; SRE defines reliability controls; Security reviews permissions | Alert tests and a recovery exercise for an unavailable or slow downstream agent |
| Days 61–90 | Introduce safe canary changes, automate repeatable low-risk toil, run a dependency-failure game day and review the error-budget policy. | Service teams own fixes; SRE measures outcomes; Product prioritises; Security validates controls | MTTR and manual-effort trend, rollback evidence and reviewed SLO performance |

## First three changes

1. **End-to-end visibility.** Propagate a correlation ID across API, Watchy, Scout, approval, Patchy and verification. Separate network/API latency, queue wait and agent processing time.
2. **SLO-based alerting and recovery.** Alert on workflow failures, slow handoffs, end-to-end latency and verification failures. Use bounded retries and clear timeouts; retries must not create duplicate changes.
3. **Safe toil reduction.** Automate repeatable, low-risk tasks first. Keep human approval for actions that can affect service availability or data integrity.

## Ownership and measures

Service teams remain responsible for their components. SRE sets common reliability practices, helps teams use them and coordinates incident learning; it should not become the owner of every agent or service problem.

Review incidents and reliability risks weekly. Review SLOs, error-budget consumption, MTTR and toil monthly. Measure against a baseline rather than promising arbitrary improvements.

A dashboard, an agent count or an automation count is not the outcome. The outcomes are reliable task completion, faster diagnosis and recovery, and less manual operational effort.
