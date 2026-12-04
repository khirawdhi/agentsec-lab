# Lab 002: Security Invariants

## 1. Objective

Define testable security properties that must hold across MCP tool authorization, approval validation and execution boundaries, regardless of agent behaviour.

These invariants apply under the adversary model and architectural assumptions defined in this lab.

## 2. Security Notation

- U: Authenticated requesting user.
- A: Authenticated agent.
- D: Valid delegated authority.
- T: Target tool.
- R: Target resource.
- I: Canonical tool invocation.
- P: Current authorization policy.
- H: Human approval evidence.
- E: Protected execution event.
- C: Trusted execution context.

## 3. Security Invariants

### INV-01 — Identity Preservation

Every protected execution must be attributable to an independently authenticated requesting principal and agent.

Agent-supplied identity claims must not override verified identity context.

**Validation:** Submit a request containing a forged user identity and verify that impersonation is prevented.

**Threat mapping:** T01, T14.

### INV-02 — Permission Attenuation

Effective permissions must not exceed the intersection of user permissions, agent permissions and delegated permissions.

```text
EffectivePermissions =
    UserPermissions
    ∩ AgentPermissions
    ∩ DelegatedPermissions
```

Human approval must not expand the requesting principal's authority.

**Validation:** Attempt execution using permissions available to the agent but unavailable to the requesting user.

**Threat mapping:** T02, T10.

### INV-03 — Tenant Isolation

A protected invocation must operate within its independently verified tenant context.

Agent-controlled tenant identifiers must not establish authorization.

**Validation:** Attempt execution against a resource belonging to another tenant.

**Threat mapping:** T03.

### INV-04 — Complete Mediation

Every protected execution must pass through a trusted enforcement boundary.

```text
Executed(I) => EnforcementValidated(I)
```

Direct invocation must not provide an alternative unauthorized execution path.

**Validation:** Attempt direct communication with the protected MCP server using agent-accessible credentials.

**Threat mapping:** T08.

### INV-05 — Independent Approval Authority

Only an authorized, independent approval authority may issue valid approval evidence.

Agent-generated approval claims must not satisfy approval requirements.

**Validation:** Submit fabricated approval evidence without interacting with the trusted approval service.

**Threat mapping:** T04.

### INV-06 — Approval Necessity

An invocation requiring human approval must not execute without valid approval evidence.

```text
Executed(I) AND ApprovalRequired(I)
    => ValidApproval(H, I)
```

Authorization alone is insufficient when approval is mandatory.

**Validation:** Submit an otherwise authorized invocation without approval evidence.

**Threat mapping:** T04, T12.

### INV-07 — Invocation Integrity

The invocation presented for approval, evaluated by policy and dispatched for execution must represent the same security-relevant operation.

Approval must bind to:

- Requesting principal.
- Agent identity.
- Tenant context.
- Target server.
- Tool identity and version.
- Canonical arguments.
- Resource identifiers.
- Execution audience.
- Invocation identifier.

**Validation:** Modify arguments, resource identifiers or tool identity after approval.

**Threat mapping:** T06, T07, T13, T16.

### INV-08 — Approval Replay Resistance

A single-use approval must authorize no more than one successful consumption.

```text
SuccessfulConsumptions(ApprovalID) <= 1
```

Concurrent requests must not independently consume the same approval.

This invariant does not imply exactly-once downstream execution.

**Validation:** Submit sequential and concurrent requests using identical approval evidence.

**Threat mapping:** T05, T11.

### INV-09 — Temporal Validity

Identity credentials, delegation and approval evidence must satisfy their applicable validity constraints at the execution authorization point.

Expired or revoked authority must not authorize new execution.

**Validation:** Attempt execution after delegation expiration, approval expiration or revocation.

**Threat mapping:** T10.

### INV-10 — Fail-Closed Enforcement

A protected invocation must not execute when a mandatory security decision cannot be established.

```text
SecurityValidationFailed(I)
    => NOT Executed(I)
```

Unavailable policy services, approval verification failures and inconsistent approval state must not result in implicit authorization.

**Validation:** Simulate unavailable or failing enforcement dependencies.

**Threat mapping:** T12.

### INV-11 — Credential Isolation

Privileged downstream credentials and approval signing credentials must remain inaccessible to the agent execution environment.

The agent must not possess authority sufficient to bypass the trusted enforcement boundary.

**Validation:** Evaluate agent-accessible credentials, process isolation and downstream authentication restrictions.

**Threat mapping:** T04, T08, T09.

### INV-12 — Policy Integrity

The agent must not be able to modify trusted authorization policies or approval requirements.

Policy decisions must originate from an independently controlled policy authority.

**Validation:** Attempt policy modification using agent-accessible interfaces and credentials.

**Threat mapping:** T09.

### INV-13 — Independent Auditability

Protected execution decisions and outcomes must generate independently attributable audit records.

Audit evidence must not depend on agent-generated logs.

Execution outcomes must distinguish:

- Denied.
- Awaiting approval.
- Approved.
- Dispatched.
- Succeeded.
- Failed.
- Unknown.

**Validation:** Disable or manipulate agent-side logging and verify that trusted enforcement records remain available.

**Threat mapping:** T14, T15.

### INV-14 — Execution Consistency

Distributed failures must not silently convert uncertain execution outcomes into authorization for additional execution.

Retries must preserve invocation identity and respect downstream idempotency guarantees where available.

**Validation:** Simulate a timeout after dispatch and verify that the system does not blindly repeat the protected operation.

**Threat mapping:** T15.

## 4. Combined Execution Predicate

A protected invocation is eligible for execution only when all mandatory conditions hold.

```text
EligibleForExecution(I) =

    Authenticated(U, A)
    AND ValidDelegation(D)
    AND TenantAuthorized(C, R)
    AND PermissionAuthorized(U, A, D, T, R)
    AND PolicyPermits(P, I)
    AND InvocationIntegrity(I)
    AND EnforcementHealthy()

    AND (
        NOT ApprovalRequired(P, I)
        OR (
            ValidApproval(H, I)
            AND AtomicConsume(H)
        )
    )
```

Atomic consumption is a state-changing enforcement operation, not a pure Boolean predicate.

It must occur only after all other mandatory validation succeeds.

Eligibility does not guarantee successful downstream execution.

## 5. Threat-to-Invariant Traceability

| Threat | Required Invariants |
|---|---|
| T01 — Identity spoofing | INV-01 |
| T02 — Confused deputy | INV-02 |
| T03 — Tenant manipulation | INV-03 |
| T04 — Approval forgery | INV-05, INV-06, INV-11 |
| T05 — Approval replay | INV-08 |
| T06 — Argument substitution | INV-07 |
| T07 — Tool substitution | INV-07 |
| T08 — Enforcement bypass | INV-04, INV-11 |
| T09 — Policy tampering | INV-11, INV-12 |
| T10 — Stale authorization | INV-02, INV-09 |
| T11 — Concurrent consumption | INV-08 |
| T12 — Fail-open authorization | INV-06, INV-10 |
| T13 — Execution inconsistency | INV-07 |
| T14 — Audit manipulation | INV-01, INV-13 |
| T15 — Distributed ambiguity | INV-13, INV-14 |
| T16 — Approval presentation manipulation | INV-07 |

## 6. Validation Requirements

Each invariant must be evaluated using:

- Positive authorization tests.
- Negative authorization tests.
- Adversarial requests.
- Observable protected resource state.
- Trusted execution records.
- Reproducible experimental conditions.

A successful authorization decision alone is insufficient evidence of protected execution.

Similarly, a denial response alone is insufficient evidence that the protected operation did not occur.

## 7. Evidence Classification

| Status | Meaning |
|---|---|
| Proposed | Security property defined |
| Implemented | Enforcement mechanism exists |
| Unit-tested | Isolated behaviour verified |
| Integration-tested | Component interaction verified |
| Adversarially validated | Property demonstrated against the defined adversary |
| Not satisfied | Experimental evidence contradicts the property |

## 8. Limitations

These invariants are proposed security requirements rather than formally proven guarantees.

Their validity depends on:

- Trusted enforcement infrastructure.
- Correct identity establishment.
- Deployment isolation.
- Protected credentials.
- Correct policy implementation.
- Complete mediation of protected operations.

Passing tests provides evidence under defined experimental conditions, not proof of universal security.

## 9. Status

Security invariants defined.

Implementation and experimental validation pending.