# Agentic SRE Automation — Architecture

## Purpose

This branch preserves the agent-led EC2 assessment and controlled patching demonstration separately from the Lloyds challenge submission. It shows how agent orchestration, human approval, policy controls and operational observability fit together.

## End-to-end flow

```mermaid
flowchart TD
    U[Authorised operator] --> API[API Gateway]
    API --> ID[Amazon Cognito / federated identity]
    ID --> RT[Agent runtime]
    RT --> B[Boty: read-only assessment]
    B --> G{Assessment passed?}
    G -- No --> INC[Incident / RunOps]
    G -- Yes --> S[Scout: workflow orchestration]
    S --> AP[Human approval]
    AP -- Reject / timeout --> STOP[Stop and audit]
    AP -- Approve --> P[Patchy: scoped remediation]
    P --> V[Post-change verification]
    V --> OUT[Verified result or incident]
    RT --> MCP[MCP tools via Lambda / API Gateway]
    MCP --> POL[IAM / Cedar policy checks]
    S --> SF[Step Functions: bounded concurrency]
    AP --> DB[DynamoDB approval record]
    B --> F[EC2 fleet]
    P --> F
    RT --> OT[OpenTelemetry instrumentation]
    B --> OT
    S --> OT
    P --> OT
    V --> OT
    OT --> DD[Datadog logs, metrics and traces]
    DD --> OBS[Dashboards, alerts and AI Observability]
    OBS --> GUARD[AI Guard and execution kill switch]
    RT -. model calls .-> MODEL[Approved Bedrock inference profile]
    MODEL -. planned gateway .-> KONG[Kong AI Gateway]
```

## Agent responsibilities

| Component | Responsibility | Safety boundary |
|---|---|---|
| Boty | Checks host access, disk, services and readiness | Read-only; no patch permissions |
| Scout | Builds and coordinates the remediation workflow | Cannot bypass approval |
| Human approval | Confirms or rejects the proposed change | Only authorised approvers |
| Patchy | Runs the approved patch action | Scoped write access; runs only after approval |
| Verification | Checks host/service health after the change | Patch command success is not treated as proof of recovery |

## Control and observability

- Identity is federated through Cognito; privileged actions are restricted to authorised identities.
- MCP tools are exposed through narrowly scoped Lambda/API endpoints. IAM and Cedar policy checks constrain permitted actions.
- Step Functions can bound concurrency, execution time and workflow progression across environments.
- Approval decisions and execution references are retained for audit.
- OpenTelemetry instrumentation is intended to correlate agent, tool and workflow activity. Datadog provides logs, metrics, traces and AI Observability.
- AI Guard provides a security inspection/control layer. The kill switch is a separate containment mechanism to stop agent execution when required.
- Kong AI Gateway is shown as a planned integration, not a deployed component.

## Reliability signals

Track assessment completion, approval wait time, patch success, post-patch verification success, workflow duration, tool errors, retries, agent/model latency and model cost. Alert on repeated assessment failures, stalled approvals, patch failures, verification failures and unusual agent/tool behaviour.

## What is implemented in this repository

`src/agent_reliability_demo.py` is a local deterministic simulation. It produces synthetic incident records and OTel-inspired span data for six sample instances. Tests verify failure handling, read-only assessment and the rule that Patchy is not invoked without approval.

It does **not** connect to AWS, EC2, SSH, Satellite, Cognito, Cedar, Datadog, Bedrock or Kong. It does not export real OpenTelemetry spans, execute patches or operate a live kill switch. The architecture describes the intended/claimed integration pattern; planned components are labelled as such.
