# Agent Workflow Reliability Demo

This branch contains a small, synthetic Python example showing how SRE measures can be applied to a multi-agent workflow. It is separate from the reliability challenge work on `main`.

## Workflow

```text
Request API
  -> Watchy: read-only assessment
  -> Scout: workflow orchestration
  -> Human approval
  -> Patchy: approved remediation
  -> Verification: confirm the result
  -> Metrics and incident summary
```

See [docs/agent-architecture.md](docs/agent-architecture.md) for the component responsibilities, SLI/SLO definitions and 90-day improvement plan.

## What the demo measures

- Workflow availability: successful eligible workflows divided by eligible workflows.
- End-to-end latency: request received to verified result, shown as P95.
- Agent handoff latency: time for the next agent to pick up work, shown as P95.
- Throughput: workflow requests processed per hour.
- MTTR: average supplied incident duration from detection to verified restoration.
- Error budget: failures compared with the allowed failures for the example SLO.
- Toil: estimated manual effort saved against a supplied manual baseline.

The sample intentionally includes a slow agent handoff and a failed workflow so the output shows SLO breaches and error-budget consumption.

## Run locally

Requires Python 3.10+. No third-party packages or cloud account are required.

```bash
python src/agent_reliability_demo.py --input sample-data/agent-executions.json --output sample-output/agent-incident-summary.json
python -m unittest discover -s tests -v
```

## Safety and scope

- Watchy performs read-only assessment.
- Scout cannot approve its own proposed change.
- Patchy is invoked only after explicit human approval.
- Patch execution and post-change verification are separate checks.
- Policy-blocked or approval-rejected requests are excluded from the availability denominator when marked `eligible: false`.

This is a deterministic local simulation. It does not deploy agents, call AWS services, connect to a queue or API, execute remediation, or export real OpenTelemetry spans. The input and results are synthetic. The SLO targets are demonstration assumptions, not production recommendations. The sample is too small for meaningful production SLO reporting; a real service should use a representative rolling measurement window.

No employer or customer identifiers, production configuration, credentials, account details or operational data are included.
