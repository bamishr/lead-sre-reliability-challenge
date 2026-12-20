# Agent Workflow Reliability — Architecture

## Purpose

This branch demonstrates how SRE practices can be applied to a multi-agent workflow. The example is synthetic and contains no employer, customer, environment, account or production-system details.

## End-to-end flow

```mermaid
flowchart TD
    U[Operator or client] --> API[Request API]
    API --> W[Watchy: read-only assessment]
    W --> S[Scout: orchestration]
    S --> G{Approval required?}
    G -->|Pending or rejected| STOP[Stop and record outcome]
    G -->|Approved| P[Patchy: scoped remediation]
    P --> V[Post-change verification]
    V --> OUT[Verified result or incident]
    API --> T[Correlated telemetry]
    W --> T
    S --> T
    P --> T
    V --> T
    T --> OBS[Metrics, logs and traces]
    OBS --> ALERT[SLO alerts and incident response]
```

## Agent responsibilities

| Component | Responsibility | Safety boundary |
|---|---|---|
| Watchy | Checks access, disk, required services and readiness | Read-only; no remediation permissions |
| Scout | Coordinates the workflow and prepares a proposed action | Cannot approve its own changes |
| Human approval | Accepts or rejects a proposed change | Only an authorised person can approve |
| Patchy | Executes an approved remediation | Scoped write access; approval required |
| Verification | Checks service health after the change | A successful command is not proof of recovery |

## SLI and SLO proposal

These are example starting targets for the demonstration. A production team would agree targets after measuring a baseline.

| SLI | Definition | Example SLO |
|---|---|---|
| Workflow availability | Successful eligible workflows / all eligible workflows | 99% over 30 days |
| End-to-end latency | Request received to verified result | P95 under 5 minutes |
| Agent handoff latency | Handoff request to next agent pickup | P95 under 30 seconds |
| Throughput | Workflow requests processed per hour | Establish baseline, then agree target |
| Verification success | Verified remediations / approved remediation attempts | Establish baseline, then agree target |

Policy blocks and rejected approvals are not service failures. They should be recorded and reported separately, not hidden inside the availability denominator. A real SLI also needs a clear definition of eligible requests and a consistent measurement window.

## What the Python example calculates

The local script reads synthetic workflow records and reports:

- Availability and failed workflow count.
- P95 end-to-end and agent handoff latency.
- Workflow throughput per hour.
- Error-budget consumption against the example availability SLO.
- Average MTTR from supplied incident durations.
- Estimated manual effort saved against a supplied baseline.

For a 99% availability SLO, the error budget is 1% of eligible workflows in the measurement window. If failures exceed that allowance, the budget is exhausted. The small sample in this demo is deliberately illustrative; production reporting needs a representative rolling window.

MTTR is defined here as the average time from incident detection to verified service restoration. Toil reduction is an estimate until manual effort is measured consistently before and after automation.

## Observability

For a real implementation, propagate one correlation or trace ID across the request API, Watchy, Scout, approval, Patchy and verification. Capture:

- Request count, successful and failed workflow count.
- End-to-end latency and each agent/API handoff duration.
- Queue age and worker pickup delay, if a queue is used.
- Agent/tool errors, retries, timeouts and approval wait time.
- Verification outcome and incident recovery timestamps.

Metrics show the trend, logs explain the event, and traces show where time was spent. Network/API latency, queue wait and agent processing time should be separate measurements. Do not label all handoff delay as network latency.

## 90-day improvement plan

| Period | Priority | Evidence of progress |
|---|---|---|
| Days 1–30 | Map dependencies and ownership; instrument the full workflow; agree SLIs and baseline | Correlated traces, service dashboard and agreed SLO definitions |
| Days 31–60 | Add SLO-based alerts, timeouts, bounded retries, queue-age monitoring and tested runbooks | Alert tests and recovery exercise for a slow or unavailable downstream agent |
| Days 61–90 | Add safe canary rollout, idempotency checks, low-risk toil automation and a failure game day | Measured MTTR/toil trend, rollback evidence and reviewed error-budget policy |

## Scope and limitations

The Python program is a deterministic local simulation. It does not connect to cloud services, virtual machines, SSH, identity providers, queues, APIs, patching systems, telemetry platforms or model gateways. It does not execute changes or export real OpenTelemetry spans. SLO values and sample records are assumptions for discussion, not evidence of production performance.
