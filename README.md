# Agentic Operations Demo

This branch contains a synthetic example of an agent-assisted infrastructure assessment and controlled remediation workflow. It is separate from the reliability challenge work on `main`.

## Architecture

See [docs/agent-architecture.md](docs/agent-architecture.md) for the workflow, component responsibilities, security boundaries and observability design.

```text
Authorised operator
  -> Authenticated API
  -> Agent workflow
  -> Read-only assessment
  -> Orchestration
  -> Human approval
  -> Scoped remediation
  -> Post-change verification
  -> Logs, metrics and traces
  -> Dashboards, alerts and emergency stop
```

## Run locally

Requires Python 3.10+. No third-party packages or cloud account are required.

```bash
python src/agent_reliability_demo.py --input sample-data/agent-executions.json --output sample-output/agent-incident-summary.json
python -m unittest discover -s tests -v
```

The synthetic sample includes access failure, a disk threshold breach, pending/rejected approvals, remediation failure and verification failure. The output includes counts, basic reliability measures, incident records and example trace spans.

## Safety properties demonstrated

- Assessment is read-only.
- The orchestrator cannot approve its own proposed change.
- Remediation runs only after explicit human approval.
- Remediation execution and post-change verification are measured separately.
- Failed checks stop the workflow and create an incident record.

## Scope and limitations

This is a deterministic local simulation, not a live agent runtime or remediation service. It contains no employer or customer identifiers, production configuration, credentials, account details or real operational data. It makes no external service calls. Trace records are examples, not spans exported by an OpenTelemetry SDK.

All sample data is synthetic. See [docs/agent-architecture.md](docs/agent-architecture.md).
