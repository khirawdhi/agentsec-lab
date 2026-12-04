import hashlib
import json
from decimal import Decimal, InvalidOperation
from typing import NoReturn

from agentsec.invocation.models import Invocation

MAX_JSON_BYTES = 65_536
MAX_JSON_DEPTH = 32
MAX_NUMBER_DIGITS = 128
MAX_NUMBER_EXPONENT = 308


def _reject_duplicate_keys(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    """Reject ambiguous JSON object keys."""

    result: dict[str, object] = {}

    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")

        result[key] = value

    return result


def _reject_constant(value: str) -> NoReturn:
    """Reject non-standard JSON numeric constants."""

    raise ValueError(f"Invalid JSON constant: {value}")


def _parse_number(value: str) -> Decimal:
    """Parse a bounded JSON number without precision loss."""

    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid JSON number") from exc

    if not number.is_finite():
        raise ValueError("Non-finite JSON number")

    if abs(number.adjusted()) > MAX_NUMBER_EXPONENT:
        raise ValueError("JSON number exceeds magnitude limit")

    if len(number.as_tuple().digits) > MAX_NUMBER_DIGITS:
        raise ValueError("JSON number exceeds precision limit")

    if number.adjusted() >= MAX_NUMBER_DIGITS:
        raise ValueError("JSON number exceeds precision limit")

    return number


def _serialize_number(number: Decimal) -> str:
    """Serialize a decimal without rounding."""

    if number.is_zero():
        return "0"

    result = format(number, "f")

    if "." in result:
        result = result.rstrip("0").rstrip(".")

    return result


def _serialize(value: object) -> str:
    """Serialize supported JSON values deterministically."""

    if value is None:
        return "null"

    if isinstance(value, bool):
        return "true" if value else "false"

    if isinstance(value, Decimal):
        return _serialize_number(value)

    if isinstance(value, int):
        return str(value)

    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)

    if isinstance(value, (list, tuple)):
        return "[" + ",".join(_serialize(item) for item in value) + "]"

    if isinstance(value, dict):
        items = (f"{_serialize(key)}:{_serialize(value[key])}" for key in sorted(value))

        return "{" + ",".join(items) + "}"

    raise ValueError(f"Unsupported JSON type: {type(value).__name__}")


def _validate_structure(
    value: object,
    depth: int = 0,
) -> None:
    """Validate nesting depth and Unicode scalar values."""

    if depth > MAX_JSON_DEPTH:
        raise ValueError("JSON exceeds nesting depth limit")

    if isinstance(value, str):
        value.encode("utf-8")
        return

    if isinstance(value, dict):
        for key, item in value.items():
            _validate_structure(key, depth + 1)
            _validate_structure(item, depth + 1)

    elif isinstance(value, list):
        for item in value:
            _validate_structure(item, depth + 1)


def _parse_arguments(arguments_json: bytes) -> dict[str, object]:
    """Validate and parse untrusted tool arguments."""

    if len(arguments_json) > MAX_JSON_BYTES:
        raise ValueError("Tool arguments exceed size limit")

    try:
        arguments: object = json.loads(
            arguments_json.decode("utf-8"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_int=_parse_number,
            parse_float=_parse_number,
            parse_constant=_reject_constant,
        )
    except RecursionError as exc:
        raise ValueError("JSON exceeds nesting depth limit") from exc

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object")

    _validate_structure(arguments)

    canonical = _serialize(arguments).encode("utf-8")

    if len(canonical) > MAX_JSON_BYTES:
        raise ValueError("Canonical arguments exceed size limit")

    return arguments


def canonicalize_arguments(arguments_json: bytes) -> bytes:
    """Validate and deterministically serialize tool arguments."""

    return _serialize(_parse_arguments(arguments_json)).encode("utf-8")


def canonicalize_invocation(invocation: Invocation) -> bytes:
    """Serialize all security-relevant invocation attributes."""

    payload = {
        "schema_version": 1,
        "invocation_id": invocation.invocation_id,
        "principal_id": invocation.context.principal_id,
        "agent_id": invocation.context.agent_id,
        "tenant_id": invocation.context.tenant_id,
        "delegation_id": invocation.context.delegation_id,
        "server_id": invocation.server_id,
        "tool_name": invocation.tool_name,
        "tool_version": invocation.tool_version,
        "resource_ids": invocation.resource_ids,
        "arguments": _parse_arguments(invocation.arguments_json),
        "audience": invocation.audience,
    }

    return _serialize(payload).encode("utf-8")


def invocation_digest(invocation: Invocation) -> str:
    """Generate a SHA-256 digest of the resolved invocation."""

    return hashlib.sha256(canonicalize_invocation(invocation)).hexdigest()
