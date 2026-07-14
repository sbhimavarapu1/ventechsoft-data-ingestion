"""Record validation helpers."""

from collections.abc import Iterable, Mapping
from typing import Any


def validate_required_fields(
    record: Mapping[str, Any], required_fields: Iterable[str]
) -> list[str]:
    """Return validation errors for missing or blank required fields.

    A value is treated as blank when it is ``None`` or an empty/whitespace-only
    string. Numeric zero and ``False`` are valid values.
    """

    errors: list[str] = []

    for field in required_fields:
        if field not in record:
            errors.append(f"missing required field: {field}")
            continue

        value = record[field]
        if value is None or (isinstance(value, str) and not value.strip()):
            errors.append(f"blank required field: {field}")

    return errors
