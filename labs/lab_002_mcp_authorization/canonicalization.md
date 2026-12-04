# Invocation Canonicalization Contract

## Purpose

The invocation canonicalization module provides a deterministic representation of a resolved tool invocation for authorization and independent approval binding.

The module supports INV-07 (Invocation Integrity) and provides structural support for INV-01 (Identity Preservation) and INV-14 (Execution Consistency).

## Trust Model

- Invocation requests originate from untrusted agents.
- Trusted identity context must be established independently.
- Invocation resolution must occur within trusted infrastructure.
- Immutable Python objects are not security isolation boundaries.
- Canonicalization does not establish identity authenticity or authorization.

## Serialization Profile

The implementation defines a custom, versioned JSON serialization profile.

- UTF-8 encoding.
- Deterministic object key ordering.
- Removal of insignificant whitespace.
- Preservation of array and resource identifier ordering.
- Exact decimal parsing without binary floating-point conversion.
- Normalization of equivalent numeric representations.
- Rejection of duplicate object keys.
- Rejection of non-finite numbers.
- Rejection of invalid Unicode scalar values.
- Requirement for tool arguments to be a JSON object.

The profile is not RFC 8785 compliant.

## Input Restrictions

| Restriction | Limit |
|---|---|
| Raw argument size | 65,536 bytes |
| Canonical argument size | 65,536 bytes |
| Structural depth | 32 |
| Decimal coefficient digits | 128 |
| Absolute adjusted exponent | 308 |
| Expanded integer digits | 128 |

These limits are research implementation constraints rather than MCP protocol requirements.

## Invocation Binding

The SHA-256 digest covers:

- Serialization schema version
- Invocation identifier
- Principal identifier
- Agent identifier
- Tenant identifier
- Delegation identifier
- Server identifier
- Tool name and version
- Resource identifiers
- Canonical tool arguments
- Execution audience

Approval-specific attributes, including policy version, approver identity, expiration and approval identifiers, will be bound separately by the approval authority.

## Security Evidence

The unit tests demonstrate:

- Structural separation of untrusted requests and trusted identity context.
- Ordinary runtime immutability.
- Deterministic serialization for tested inputs.
- Rejection of malformed and ambiguous arguments.
- Preservation of tested high-precision numeric values.
- Digest sensitivity to security-relevant field substitution.
- Canonicalization idempotence for tested inputs.
- Enforcement of configured argument restrictions.

A numeric precision ambiguity was reproduced using the default Python JSON floating-point parser and remediated through exact decimal parsing.

## Limitations

- SHA-256 provides an invocation fingerprint, not proof of authenticity.
- Identity verification and authorization are not implemented by this module.
- Approval signing and verification remain outside its scope.
- Depth validation occurs after parsing.
- Canonical output size validation occurs after serialization.
- Strict resource-exhaustion resistance is not established.
- Cross-language interoperability has not been validated.
- Downstream execution must preserve compatible argument semantics.
- Idempotence has been tested for selected inputs rather than formally proven.
- Replay resistance and complete mediation require independent enforcement.

## Validation Status

Implemented and unit tested.

Integration testing, distributed enforcement and adversarial validation remain pending.