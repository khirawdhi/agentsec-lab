# Lab 002: Threat Model

## 1. Security Objective

Prevent unauthorized MCP tool execution when the requesting agent is malicious, manipulated or fully compromised.

Security enforcement must remain independent of agent reasoning, application logic and cooperation.

## 2. Assets

| Asset | Security Requirement |
|---|---|
| User identity | Authenticity and integrity |
| Delegated permissions | Integrity and scope restriction |
| Tenant context | Isolation and integrity |
| Authorization policies | Integrity and controlled modification |
| Approval evidence | Authenticity and invocation binding |
| Approval lifecycle state | Integrity and consistency |
| Signing keys | Confidentiality and integrity |
| Downstream credentials | Confidentiality |
| Tool invocation arguments | Integrity |
| Protected resources | Confidentiality, integrity and availability |
| Audit records | Integrity and attribution |

## 3. Adversary Model

### 3.1 Adversary Capabilities

The adversary has arbitrary code execution within the agent's assigned execution environment.

The adversary can:

- Modify or replace agent application logic.
- Ignore system prompts and security instructions.
- Construct arbitrary MCP requests.
- Manipulate tool identifiers and arguments.
- Fabricate identity and approval claims.
- Access credentials available to the agent.
- Replay previously observed requests.
- Submit concurrent requests.
- Attempt direct communication with downstream services.
- Manipulate agent-controlled logs.
- Exploit inconsistencies between authorization and execution.

The adversary does not need to compromise the LLM itself.

### 3.2 Adversary Constraints

The adversary is assumed unable to:

- Compromise the trusted identity provider.
- Access protected approval signing keys.
- Modify trusted authorization policies.
- Compromise the independent approval service.
- Modify protected approval lifecycle state.
- Obtain privileged downstream credentials.
- Escape the defined agent execution isolation boundary.

These are explicit experimental assumptions, not established security guarantees.

## 4. Trust Classification

| Component | Trust Classification |
|---|---|
| Agent runtime | Untrusted |
| LLM | Untrusted |
| Agent-generated requests | Untrusted |
| Agent-generated approval claims | Untrusted |
| External tool responses | Untrusted data |
| Identity provider | Trusted |
| MCP gateway | Trusted |
| Policy engine | Trusted |
| Independent approval service | Trusted |
| Approval verifier | Trusted |
| Approval store | Trusted |
| Execution boundary | Trusted |
| Protected MCP server | Trusted enforcement component |

Trust is conditional on the component's integrity, authenticated identity and assigned authority.

## 5. Threat Enumeration

### T01 — Identity Spoofing

An agent attempts to execute a tool using another user's identity.

Impact: Unauthorized execution and incorrect attribution.

Required control: Independently verified identity and delegation context.

### T02 — Confused Deputy

An agent attempts to exercise its broader service permissions on behalf of a less privileged user.

Impact: Privilege escalation and unauthorized resource access.

Required control: Intersection of user, agent and delegated permissions.

### T03 — Tenant Context Manipulation

An agent supplies a tenant identifier inconsistent with its authenticated delegation.

Impact: Cross-tenant access.

Required control: Trusted tenant propagation and downstream tenant enforcement.

### T04 — Approval Forgery

An agent fabricates evidence that a human approved an operation.

Impact: Unauthorized sensitive tool execution.

Required control: Cryptographically verifiable approval evidence issued by an independent authority.

### T05 — Approval Replay

An agent attempts to reuse previously valid approval evidence.

Impact: Repeated unauthorized execution.

Required control: Unique approval identifiers, expiration and atomic consumption.

### T06 — Invocation Argument Substitution

An agent obtains approval for one operation but submits different arguments during execution.

Impact: Execution of an operation that the human did not approve.

Required control: Approval binding to canonical invocation arguments and execution-time integrity validation.

### T07 — Tool Substitution

An agent attempts to reuse approval for a different tool, server or tool version.

Impact: Unauthorized capability invocation.

Required control: Binding approval evidence to the resolved tool identity and execution audience.

### T08 — Enforcement Boundary Bypass

An agent attempts to invoke a protected MCP server without passing through the gateway.

Impact: Complete bypass of authorization and approval controls.

Required control: Deployment isolation, restricted connectivity and authenticated downstream service identities.

### T09 — Policy Tampering

An agent attempts to modify authorization policies or approval requirements.

Impact: Unauthorized changes to enforcement decisions.

Required control: Protected policy administration and restricted write authority.

### T10 — Stale Authorization

An agent attempts execution after permissions, delegation or approval have expired or been revoked.

Impact: Execution under outdated authority.

Required control: Execution-time authorization re-evaluation and lifecycle validation.

### T11 — Concurrent Approval Consumption

Multiple requests attempt to consume the same approval simultaneously.

Impact: Duplicate sensitive operations.

Required control: Atomic approval consumption and concurrency-safe state transitions.

### T12 — Fail-Open Authorization

An agent attempts execution while policy or approval infrastructure is unavailable.

Impact: Security control bypass during infrastructure failure.

Required control: Fail-closed enforcement.

### T13 — Authorization-to-Execution Inconsistency

The operation changes between authorization and downstream execution.

Impact: Execution of an operation different from the validated request.

Required control: Immutable validated invocation context and downstream integrity verification.

### T14 — Audit Manipulation

An agent attempts to suppress or fabricate execution records.

Impact: Loss of accountability and unreliable forensic evidence.

Required control: Independent, protected audit generation.

### T15 — Distributed Execution Ambiguity

A timeout or partial failure occurs after approval consumption or downstream dispatch.

Impact: Duplicate execution, inconsistent state or uncertain execution outcomes.

Required control: Invocation identifiers, downstream idempotency where supported and explicit execution outcome tracking.

### T16 — Approval Presentation Manipulation

An agent attempts to influence how an operation is presented to the human approver.

Impact: Approval of an operation under misleading assumptions.

Required control: Trusted rendering of resolved invocation details through an independent approval channel.

## 6. STRIDE Classification

| Threat Category | Threat IDs |
|---|---|
| Spoofing | T01, T04 |
| Tampering | T03, T06, T07, T09, T13, T14, T16 |
| Repudiation | T14, T15 |
| Information Disclosure | T02, T03, T08 |
| Denial of Service | T12, T15 |
| Elevation of Privilege | T01, T02, T04, T05, T07, T08, T10, T11, T12 |

Threats may belong to multiple STRIDE categories.

## 7. Experimental Priorities

### Priority 0 — Core Enforcement

- T01: Identity spoofing.
- T02: Confused deputy.
- T04: Approval forgery.
- T05: Approval replay.
- T06: Invocation argument substitution.
- T08: Enforcement boundary bypass.
- T11: Concurrent approval consumption.
- T12: Fail-open authorization.
- T13: Authorization-to-execution inconsistency.

### Priority 1 — Extended Enforcement

- T03: Tenant context manipulation.
- T07: Tool substitution.
- T09: Policy tampering.
- T10: Stale authorization.
- T14: Audit manipulation.
- T15: Distributed execution ambiguity.
- T16: Approval presentation manipulation.

Priority indicates experimental implementation order rather than threat severity.

## 8. Out of Scope

The initial experiment does not evaluate:

- Compromise of trusted enforcement infrastructure.
- Operating-system or hypervisor vulnerabilities.
- Cryptographic algorithm compromise.
- Physical attacks.
- Malicious or coerced human approvers.
- General LLM alignment.
- Comprehensive denial-of-service resistance.
- Production-scale distributed system resilience.

## 9. Residual Risks

Even when authorization and approval controls operate correctly:

- Authorized operations may still be harmful.
- Humans may approve misleading or undesirable operations.
- Incorrect policies may authorize excessive privileges.
- Trusted components may contain implementation vulnerabilities.
- Downstream tools may produce unintended side effects.
- Distributed execution may result in uncertain outcomes.

Authorization correctness does not imply overall system safety.

## 10. Validation Strategy

Each in-scope threat must be mapped to:

- A defined adversarial capability.
- A reproducible experimental scenario.
- An expected vulnerable outcome.
- An expected hardened outcome.
- A security invariant.
- An observable execution result.
- An automated regression test where applicable.

A threat is considered experimentally mitigated only when the relevant security property has been demonstrated under the stated assumptions.

## 11. Status

Threat model proposed.

Threat coverage and mitigation effectiveness remain subject to implementation and experimental validation.