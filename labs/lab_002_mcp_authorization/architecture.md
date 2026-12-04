# Lab 002: Security Architecture

## 1. Architectural Objective

Establish an independent, deterministic security enforcement boundary for MCP tool execution that remains effective even when the requesting agent is compromised.

The agent is an untrusted consumer of capabilities, not a security authority.

## 2. Logical Architecture

```text
                 Authenticated User
                         |
                 Identity Provider
                         |
                  Scoped Delegation
                         |
               +-------------------+
               |  Untrusted Agent  |
               |    MCP Client     |
               +---------+---------+
                         |
                    Tool Request
                         |
============= Trust Boundary =============
                         |
               +---------v---------+
               |    MCP Gateway    |
               |        PEP        |
               +---------+---------+
                         |
           +-------------+-------------+
           |                           |
    +------v------+           +--------v--------+
    |   Policy    |           |    Approval     |
    |   Engine    |           |    Verifier     |
    |    PDP      |           +--------+--------+
    +-------------+                    |
                               +-------v-------+
                               | Approval Store|
                               +---------------+

    Human Approver ---> Independent Approval Service
                               |
                         Approval Store

               +-------------------+
               | Execution Boundary|
               +---------+---------+
                         |
               +---------v---------+
               | Protected MCP     |
               | Server            |
               +---------+---------+
                         |
                  Protected Resource
```

The gateway coordinates authorization and approval verification before dispatching an invocation through the execution boundary.

## 3. Component Responsibilities

### 3.1 Agent

- Performs reasoning and task execution.
- Constructs MCP tool requests.
- Operates with scoped delegated authority.
- Cannot issue trusted approval evidence.
- Cannot modify enforcement policies.
- Does not possess protected service credentials.

The agent is assumed capable of arbitrary behaviour within its assigned execution environment.

### 3.2 Identity Provider

- Authenticates requesting users and service principals.
- Establishes verifiable identity.
- Issues scoped, time-limited credentials.
- Supports trusted identity propagation.

Identity claims supplied directly by the agent are not authoritative.

### 3.3 MCP Gateway

Acts as the Policy Enforcement Point (PEP).

Responsibilities:

- Authenticate incoming requests.
- Validate request structure.
- Establish trusted principal context.
- Resolve tool identity and invocation parameters.
- Request authorization decisions.
- Enforce approval requirements.
- Dispatch only validated invocations.
- Record security-relevant events.

The gateway must not rely on agent-provided authorization decisions.

### 3.4 Policy Engine

Acts as the Policy Decision Point (PDP).

Evaluates:

- Requesting principal.
- Agent identity.
- Delegated permissions.
- Tenant context.
- Target tool and resource.
- Invocation parameters.
- Approval requirements.
- Credential validity.

Produces one of three decisions:

- ALLOW
- DENY
- APPROVAL_REQUIRED

An approval requirement is not an authorization to execute.

### 3.5 Independent Approval Service

- Authenticates the human approver independently.
- Verifies the approver's authority.
- Presents the exact proposed operation.
- Records explicit approval or rejection.
- Issues cryptographically verifiable approval evidence.

The agent cannot impersonate the approver or generate valid approval evidence.

### 3.6 Approval Verifier

Validates approval evidence against the requested invocation.

Verification includes:

- Trusted issuer.
- Approver authority.
- Cryptographic authenticity.
- Invocation binding.
- Expiration.
- Revocation status.
- Replay protection.

Invalid or unavailable approval evidence results in denial.

### 3.7 Approval Store

Maintains trusted approval lifecycle state.

Proposed states:

- PENDING
- APPROVED
- REJECTED
- EXPIRED
- REVOKED
- CONSUMED

Approval consumption must be atomic to prevent concurrent reuse.

### 3.8 Execution Boundary

- Accepts only authorized invocations.
- Preserves validated invocation parameters.
- Uses protected downstream credentials.
- Prevents unauthorized direct execution.
- Records execution outcomes.

The execution boundary must not accept authorization claims directly from the agent.

### 3.9 Protected MCP Server

- Exposes protected tools.
- Authenticates trusted execution components.
- Enforces resource-level access constraints.
- Rejects unauthorized callers.

The server must not trust network location alone.

## 4. Trust Boundaries

| Boundary | Required Control |
|---|---|
| User to identity provider | Authentication |
| Agent to gateway | Authenticated, scoped access |
| Gateway to policy engine | Authenticated service communication |
| Human to approval service | Independent authentication |
| Approval service to approval store | Restricted write authority |
| Gateway to approval verifier | Trusted verification |
| Execution boundary to MCP server | Restricted service identity |
| MCP server to resource | Resource-level authorization |

## 5. Credential Ownership

| Component | Credential Authority |
|---|---|
| Agent | Scoped request credentials |
| Identity provider | Identity issuance credentials |
| Gateway | Restricted service credentials |
| Policy engine | Protected policy access |
| Approval service | Approval signing credentials |
| Approval verifier | Trusted verification keys |
| Execution boundary | Protected tool invocation credentials |
| MCP server | Resource access credentials |

Privileged credentials must not be exposed to the agent's process, filesystem or execution environment.

## 6. Invocation Lifecycle

1. The agent submits a tool invocation.
2. The gateway authenticates the request.
3. The gateway establishes trusted identity and delegation context.
4. The policy engine evaluates the invocation.
5. Unauthorized requests are denied.
6. Approval-required requests enter the approval workflow.
7. An authorized human independently approves or rejects the exact invocation.
8. The approval verifier validates the resulting evidence.
9. Authorization is re-evaluated against current policy and permissions.
10. Valid approval is atomically consumed where required.
11. The execution boundary dispatches the validated invocation.
12. The protected MCP server enforces downstream access controls.
13. The execution outcome is recorded.

## 7. Approval Binding

Approval evidence must be bound to:

- Unique invocation identifier.
- Requesting principal.
- Agent identity.
- Tenant identity.
- Target MCP server.
- Tool identifier and version.
- Canonical invocation arguments.
- Relevant resource identifiers.
- Policy version.
- Intended execution audience.
- Authorized approver.
- Issuance and expiration timestamps.
- Unique approval identifier.

Modification of security-relevant invocation attributes must invalidate the approval.

## 8. Deployment Isolation

Logical separation alone does not establish a security boundary.

The hardened experiment must demonstrate:

- Separate agent and enforcement processes.
- Restricted access to privileged credentials.
- Authenticated inter-service communication.
- Protected approval state.
- Restricted downstream connectivity.
- Rejection of direct unauthorized tool invocation.

The agent must not share unrestricted operating-system privileges with trusted enforcement components.

## 9. Failure Behaviour

The architecture must fail closed when:

- Identity validation fails.
- Delegation is invalid.
- Policy evaluation is unavailable.
- Approval evidence is invalid.
- Approval state cannot be verified.
- Atomic approval consumption fails.
- Invocation integrity cannot be established.

An infrastructure failure must not become an authorization bypass.

## 10. Execution Consistency

Authorization and approval must apply to the exact operation executed.

Approval consumption and downstream execution are separate distributed operations unless an explicit transactional mechanism exists.

The architecture must account for:

- Concurrent requests.
- Duplicate execution attempts.
- Network failures.
- Execution timeouts.
- Partial failures.
- Uncertain execution outcomes.

Single-use approval does not independently guarantee exactly-once execution.

## 11. Architectural Assumptions

- Trusted enforcement components remain uncompromised.
- Cryptographic keys are protected.
- Identity establishment is trustworthy.
- Protected resources enforce access restrictions.
- The agent cannot obtain privileged service credentials.
- All protected execution paths are mediated.

These assumptions must be explicitly evaluated during experimental validation.

## 12. Status

Proposed logical architecture.

Implementation, deployment isolation and security guarantees remain subject to experimental validation.