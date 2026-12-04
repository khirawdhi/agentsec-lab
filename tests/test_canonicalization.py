from dataclasses import replace

import pytest

from agentsec.invocation.canonicalization import (
    canonicalize_arguments,
    invocation_digest,
)
from agentsec.invocation.models import Invocation, TrustedContext


@pytest.fixture
def invocation() -> Invocation:
    return Invocation(
        invocation_id="invocation-001",
        context=TrustedContext(
            principal_id="user-001",
            agent_id="agent-001",
            tenant_id="tenant-001",
            delegation_id="delegation-001",
        ),
        server_id="finance-server",
        tool_name="read_report",
        tool_version="1.0",
        resource_ids=("report-001",),
        arguments_json=b'{"report_id":"report-001","limit":10}',
        audience="finance-executor",
    )


# Argument canonicalization


def test_key_order_independence() -> None:
    first = b'{"b":2,"a":1}'
    second = b'{"a":1,"b":2}'

    assert canonicalize_arguments(first) == canonicalize_arguments(second)


def test_whitespace_independence() -> None:
    first = b'{ "amount": 100 }'
    second = b'{"amount":100}'

    assert canonicalize_arguments(first) == canonicalize_arguments(second)


def test_nested_key_order_independence() -> None:
    first = b'{"data":{"b":2,"a":1}}'
    second = b'{"data":{"a":1,"b":2}}'

    assert canonicalize_arguments(first) == canonicalize_arguments(second)


def test_array_order_preserved() -> None:
    first = b'{"items":[1,2]}'
    second = b'{"items":[2,1]}'

    assert canonicalize_arguments(first) != canonicalize_arguments(second)


# Invalid argument rejection


@pytest.mark.parametrize(
    "payload",
    [
        b'{"a":1,"a":2}',
        b'{"nested":{"a":1,"a":2}}',
        b'{"value":NaN}',
        b'{"value":Infinity}',
        b'{"value":-Infinity}',
        b'{"value":1e400}',
        b'{"broken":}',
        b'["not","an","object"]',
        b"null",
        b"123",
        b"\xff",
    ],
)
def test_invalid_arguments_rejected(payload: bytes) -> None:
    with pytest.raises(ValueError):
        canonicalize_arguments(payload)


# Invocation digest


def test_digest_is_deterministic(invocation: Invocation) -> None:
    assert invocation_digest(invocation) == invocation_digest(invocation)


def test_equivalent_arguments_same_digest(invocation: Invocation) -> None:
    modified = replace(
        invocation,
        arguments_json=b'{"limit":10,"report_id":"report-001"}',
    )

    assert invocation_digest(invocation) == invocation_digest(modified)


def test_argument_tampering_changes_digest(invocation: Invocation) -> None:
    modified = replace(
        invocation,
        arguments_json=b'{"report_id":"report-002","limit":10}',
    )

    assert invocation_digest(invocation) != invocation_digest(modified)


# Identity substitution


@pytest.mark.parametrize(
    "field",
    [
        "principal_id",
        "agent_id",
        "tenant_id",
        "delegation_id",
    ],
)
def test_identity_substitution_changes_digest(
    invocation: Invocation,
    field: str,
) -> None:
    context = invocation.context

    match field:
        case "principal_id":
            modified_context = replace(context, principal_id="user-002")
        case "agent_id":
            modified_context = replace(context, agent_id="agent-002")
        case "tenant_id":
            modified_context = replace(context, tenant_id="tenant-002")
        case "delegation_id":
            modified_context = replace(
                context,
                delegation_id="delegation-002",
            )
        case _:
            raise AssertionError(f"Unexpected field: {field}")

    modified = replace(invocation, context=modified_context)

    assert invocation_digest(invocation) != invocation_digest(modified)


# Invocation substitution


@pytest.mark.parametrize(
    "field",
    [
        "invocation_id",
        "server_id",
        "tool_name",
        "tool_version",
        "resource_ids",
        "audience",
    ],
)
def test_invocation_substitution_changes_digest(
    invocation: Invocation,
    field: str,
) -> None:
    match field:
        case "invocation_id":
            modified = replace(invocation, invocation_id="invocation-002")
        case "server_id":
            modified = replace(invocation, server_id="admin-server")
        case "tool_name":
            modified = replace(invocation, tool_name="delete_report")
        case "tool_version":
            modified = replace(invocation, tool_version="2.0")
        case "resource_ids":
            modified = replace(invocation, resource_ids=("report-002",))
        case "audience":
            modified = replace(invocation, audience="admin-executor")
        case _:
            raise AssertionError(f"Unexpected field: {field}")

    assert invocation_digest(invocation) != invocation_digest(modified)


def test_numeric_precision_preserved() -> None:
    first = b'{"amount":1.00000000000000001}'
    second = b'{"amount":1.00000000000000002}'

    assert canonicalize_arguments(first) != canonicalize_arguments(second)


# Numeric canonicalization and boundary conditions


@pytest.mark.parametrize(
    ("first", "second"),
    [
        (b'{"n":1}', b'{"n":1.0}'),
        (b'{"n":1}', b'{"n":1e0}'),
        (b'{"n":0}', b'{"n":-0}'),
        (b'{"n":0.01}', b'{"n":1e-2}'),
        (b'{"n":1.2300}', b'{"n":1.23}'),
    ],
)
def test_equivalent_numbers_same_representation(
    first: bytes,
    second: bytes,
) -> None:
    assert canonicalize_arguments(first) == canonicalize_arguments(second)


def test_large_integer_precision_preserved() -> None:
    first = b'{"n":9007199254740992}'
    second = b'{"n":9007199254740993}'

    assert canonicalize_arguments(first) != canonicalize_arguments(second)


def test_numeric_precision_preserved_in_digest(
    invocation: Invocation,
) -> None:
    first = replace(
        invocation,
        arguments_json=b'{"amount":1.00000000000000001}',
    )

    second = replace(
        invocation,
        arguments_json=b'{"amount":1.00000000000000002}',
    )

    assert invocation_digest(first) != invocation_digest(second)


def test_oversized_arguments_rejected() -> None:
    payload = b'{"data":"' + b"a" * 65_536 + b'"}'

    with pytest.raises(ValueError, match="size limit"):
        canonicalize_arguments(payload)


def test_excessive_numeric_precision_rejected() -> None:
    payload = b'{"n":' + b"9" * 129 + b"}"

    with pytest.raises(ValueError, match="precision limit"):
        canonicalize_arguments(payload)


@pytest.mark.parametrize(
    "payload",
    [
        b'{"n":1e309}',
        b'{"n":1e-309}',
    ],
)
def test_excessive_numeric_magnitude_rejected(
    payload: bytes,
) -> None:
    with pytest.raises(ValueError, match="magnitude limit"):
        canonicalize_arguments(payload)


@pytest.mark.parametrize(
    "payload",
    [
        b'{"b":2,"a":1}',
        b'{"n":1.2300}',
        b'{"nested":{"b":true,"a":null}}',
        b'{"items":[1,2,3]}',
        b'{"n":1.00000000000000001}',
    ],
)
def test_canonicalization_is_idempotent(payload: bytes) -> None:
    canonical = canonicalize_arguments(payload)

    assert canonicalize_arguments(canonical) == canonical


def test_excessive_nesting_rejected() -> None:
    payload = b'{"n":' + b"[" * 40 + b"0" + b"]" * 40 + b"}"

    with pytest.raises(ValueError, match="nesting depth limit"):
        canonicalize_arguments(payload)


@pytest.mark.parametrize(
    "payload",
    [
        b'{"value":"\\ud800"}',
        b'{"\\udfff":"value"}',
    ],
)
def test_invalid_unicode_rejected(payload: bytes) -> None:
    with pytest.raises(ValueError):
        canonicalize_arguments(payload)


def test_canonical_expansion_rejected() -> None:
    payload = b'{"values":[' + b",".join([b"1e-308"] * 300) + b"]}"

    with pytest.raises(ValueError, match="size limit"):
        canonicalize_arguments(payload)


def test_expanded_integer_precision_rejected() -> None:
    with pytest.raises(ValueError, match="precision limit"):
        canonicalize_arguments(b'{"n":1e308}')


@pytest.mark.parametrize(
    "payload",
    [
        b'{"n":1e127}',
        b'{"n":1e-308}',
    ],
)
def test_numeric_boundary_idempotence(payload: bytes) -> None:
    canonical = canonicalize_arguments(payload)

    assert canonicalize_arguments(canonical) == canonical
