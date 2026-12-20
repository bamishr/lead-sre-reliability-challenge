# Incident exercise: processing backlog and stale events

This is a tabletop exercise using a fictional scenario. It describes an operational response; it does not execute remediation.

## Scenario

A routine worker release introduces a processing defect. The ingestion API continues accepting requests, but worker throughput drops. Queue age increases, event freshness falls below its objective and completeness begins to fall after the agreed processing grace period.

## Exercise timeline

| Stage | Evidence to collect | Expected decision |
|---|---|---|
| Detect | Queue oldest-message age, worker success rate, freshness and completeness | Declare an incident when user/data impact is confirmed |
| Triage | Change timeline, worker errors, dependency health, dead-letter growth and traces | Identify whether the release or a dependency is the likely cause |
| Mitigate | Compare rollback risk with pausing or scaling consumers | Prefer a reversible action that preserves queued messages |
| Verify | Worker throughput, queue age trend, event IDs reconciled, freshness cohort | Do not declare recovery from pod health alone |
| Recover | Drain backlog at a safe rate; inspect dead-letter messages | Replay only after idempotency, ordering and duplicate handling are verified |
| Learn | Timeline, contributing factors, alert quality and action owners | Record blameless follow-up actions with due dates |

## Guardrails

- Preserve source events and queue contents during investigation.
- Do not purge or bulk-replay messages to make queue depth look healthy.
- Confirm consumer idempotency and ordering requirements before replay.
- Use a bounded canary or small batch for replay, then compare event IDs and outcomes.
- Keep a human decision-maker responsible for high-impact recovery actions.
- Roll back if verification shows data loss, duplicate processing or renewed errors.

## Exit criteria

The incident is not resolved until all of the following are true:

- The triggering failure is stopped or mitigated.
- Queue age is decreasing and returns within the agreed objective.
- Eligible events are reconciled by identity, not only by aggregate count.
- Freshness returns within its objective for a complete observation window.
- No unexpected dead-letter growth or duplicate processing remains.
- The service owner accepts the residual risk and follow-up actions are assigned.

## Discussion questions

1. Which alert should fire first, and which should be correlated as symptoms?
2. What evidence distinguishes a bad release from a downstream dependency failure?
3. What is the safest rollback or consumer-pause decision?
4. How is completeness proven after recovery?
5. Which steps are safe to automate, and which require approval?

This exercise is a documented scenario, not evidence that recovery automation or a live integration exists in this repository.
