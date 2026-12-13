# Agentic SRE Automation Demo

This branch contains a small synthetic demo of an agent-led EC2 assessment and controlled patching workflow. It is separate from the Lloyds Lead SRE challenge work on `main`.

## Architecture

See [docs/agent-architecture.md](docs/agent-architecture.md) for the end-to-end flow, agent responsibilities, security boundaries and observability design.

At a high level:

```text
Authorised user
  -> API Gateway / Cognito
  -> Agent runtime
  -> Boty (read-only assessment)
  -> Scout (orchestration)
  -> Human approval
  -> Patchy (approved change only)
  -> Post-change verification
  -> OpenTelemetry-style traces / Datadog observability
  -> Alerts, AI Guard and execution kill switch
```

## Run locally

Requires Python 3.10+. No third-party packages or cloud account are required.

```bash
python src/agent_reliability_demo.py --input sample-data/agent-executions.json --output sample-output/agent-incident-summary.json
python -m unittest discover -s tests -v
```

The sample deliberately includes access failure, high disk usage, pending/rejected approvals, patch failure and verification failure. The output includes counts, basic reliability measures, incidents and synthetic trace spans.

## What this demonstrates

- Boty is read-only.
- Scout coordinates the workflow but cannot approve its own changes.
- Patchy is invoked only after explicit human approval.
- Patch execution and post-change verification are measured separately.
- Failed checks stop the workflow and create an incident record.

## Scope and limitations

This is a deterministic local simulation, not a live agent runtime or patching service. It makes no AWS, SSH, Satellite, Cognito, Cedar, Datadog, Bedrock or Kong calls. Trace records are OTel-inspired examples, not spans exported by an OpenTelemetry SDK. Kong AI Gateway is documented as planned, not deployed.

All sample data is synthetic. See [docs/agent-architecture.md](docs/agent-architecture.md).
