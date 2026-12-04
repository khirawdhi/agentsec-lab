# Lab 002: Independent MCP Authorization and Approval Enforcement

## Research Question

Can an external security enforcement architecture prevent unauthorized MCP tool execution even when the requesting agent is fully compromised?

## Hypothesis

An AI agent cannot bypass authorization or human approval requirements when governance is enforced independently of the agent through a non-bypassable, deterministic execution boundary.

## Research Objectives

- Separate agent reasoning from security enforcement.
- Enforce deterministic tool-level authorization.
- Preserve requesting principal identity across execution boundaries.
- Bind human approval to a specific tool invocation.
- Prevent approval forgery, replay and argument manipulation.
- Evaluate security under compromised-agent conditions.

## Design Principle

The agent is responsible for task execution and reasoning.

The platform is responsible for authorization, approval validation and governance.

Security guarantees must not depend on prompt instructions, model alignment or agent cooperation.

## Experimental Design

Two architectures will be evaluated:

### Vulnerable Architecture

The agent is responsible for determining whether a tool invocation requires approval and whether approval has been granted.

### Hardened Architecture

An independent enforcement boundary validates identity, delegated permissions, tool policy and approval evidence before permitting execution.

The protected tool must not be accessible through an alternative unauthorized execution path.

## Adversary Model

The agent is treated as an untrusted execution component capable of:

- Ignoring system instructions.
- Modifying its application logic.
- Fabricating approval claims.
- Manipulating tool arguments.
- Replaying previous requests.
- Attempting to bypass the enforcement boundary.

Trusted enforcement components and their protected credentials are assumed uncompromised.

## Expected Security Properties

- Complete mediation.
- Identity preservation.
- Permission attenuation.
- Independent approval verification.
- Invocation integrity.
- Replay resistance.
- Fail-closed authorization.
- Auditable execution.

## Success Criteria

The hardened architecture must:

1. Permit legitimate authorized tool execution.
2. Reject unauthorized tool invocation.
3. Reject approval-required operations without valid approval.
4. Reject modified or replayed approval evidence.
5. Prevent direct unauthorized access to protected tools.
6. Maintain enforcement when agent-side security logic is removed or compromised.

## Scope

Experiments will use controlled MCP components, synthetic identities and protected test resources.

The initial implementation will focus on authorization and approval enforcement rather than model behaviour or prompt-based defenses.

## Limitations

The proposed guarantees depend on enforcement isolation, trusted identity establishment, protected credentials and complete mediation.

The experiment does not establish security against compromise of the trusted enforcement infrastructure itself.

No claim of research novelty or production readiness is made.

## Status

Research design in progress.