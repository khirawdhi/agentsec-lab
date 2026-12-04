from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class InvocationRequest:
    """Untrusted tool invocation received from an agent."""

    server_id: str
    tool_name: str
    arguments_json: bytes


@dataclass(frozen=True, slots=True)
class TrustedContext:
    """Identity context established by trusted infrastructure."""

    principal_id: str
    agent_id: str
    tenant_id: str
    delegation_id: str


@dataclass(frozen=True, slots=True)
class Invocation:
    """Resolved operation subject to authorization and approval."""

    invocation_id: str
    context: TrustedContext
    server_id: str
    tool_name: str
    tool_version: str
    resource_ids: tuple[str, ...]
    arguments_json: bytes
    audience: str
