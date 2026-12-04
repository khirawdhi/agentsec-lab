from dataclasses import FrozenInstanceError

import pytest

from agentsec.invocation.models import (
    Invocation,
    InvocationRequest,
    TrustedContext,
)


def test_request_contains_no_trusted_identity() -> None:
    request = InvocationRequest(
        server_id="finance-server",
        tool_name="read_report",
        arguments_json=b'{"report_id":"report-001"}',
    )

    assert not hasattr(request, "principal_id")
    assert not hasattr(request, "tenant_id")
    assert not hasattr(request, "delegation_id")


def test_request_is_immutable() -> None:
    request = InvocationRequest(
        server_id="finance-server",
        tool_name="read_report",
        arguments_json=b"{}",
    )

    with pytest.raises(FrozenInstanceError):
        request.tool_name = "delete_report"  # type: ignore[misc]


def test_trusted_context_is_immutable() -> None:
    context = TrustedContext(
        principal_id="user-001",
        agent_id="agent-001",
        tenant_id="tenant-001",
        delegation_id="delegation-001",
    )

    with pytest.raises(FrozenInstanceError):
        context.principal_id = "admin"  # type: ignore[misc]


def test_invocation_is_immutable() -> None:
    context = TrustedContext(
        principal_id="user-001",
        agent_id="agent-001",
        tenant_id="tenant-001",
        delegation_id="delegation-001",
    )

    invocation = Invocation(
        invocation_id="invocation-001",
        context=context,
        server_id="finance-server",
        tool_name="read_report",
        tool_version="1.0",
        resource_ids=("report-001",),
        arguments_json=b'{"report_id":"report-001"}',
        audience="finance-executor",
    )

    with pytest.raises(FrozenInstanceError):
        invocation.arguments_json = b"{}"  # type: ignore[misc]

    assert isinstance(invocation.arguments_json, bytes)
    assert isinstance(invocation.resource_ids, tuple)
