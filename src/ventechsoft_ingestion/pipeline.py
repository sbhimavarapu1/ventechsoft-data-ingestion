"""Local batch-ingestion pipeline for CSV, JSON, JSONL, and NDJSON files."""

from __future__ import annotations

import csv
import json
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path
from typing import Any

from .models import IngestionResult
from .validators import validate_required_fields

SUPPORTED_SUFFIXES = {".csv", ".json", ".jsonl", ".ndjson"}


def _read_csv(path: Path) -> Iterator[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None:
            raise ValueError(f"CSV file has no header row: {path}")
        yield from reader


def _read_json(path: Path) -> Iterator[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as source:
        payload = json.load(source)

    if isinstance(payload, Mapping):
        yield dict(payload)
        return

    if not isinstance(payload, list):
        raise ValueError("JSON input must be an object or an array of objects")

    for index, item in enumerate(payload, start=1):
        if not isinstance(item, Mapping):
            raise ValueError(f"JSON item {index} is not an object")
        yield dict(item)


def _read_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON on line {line_number} of {path}: {exc.msg}"
                ) from exc
            if not isinstance(item, Mapping):
                raise ValueError(f"JSONL line {line_number} is not an object")
            yield dict(item)


def read_records(path: str | Path) -> Iterator[dict[str, Any]]:
    """Yield records from a supported input file."""

    source_path = Path(path)
    if not source_path.is_file():
        raise FileNotFoundError(f"Input file not found: {source_path}")

    suffix = source_path.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        supported = ", ".join(sorted(SUPPORTED_SUFFIXES))
        raise ValueError(f"Unsupported input type '{suffix}'. Supported: {supported}")

    if suffix == ".csv":
        yield from _read_csv(source_path)
    elif suffix == ".json":
        yield from _read_json(source_path)
    else:
        yield from _read_jsonl(source_path)


def _write_json_line(handle: Any, value: Mapping[str, Any]) -> None:
    handle.write(json.dumps(value, ensure_ascii=False, default=str) + "\n")


def ingest_file(
    input_path: str | Path,
    output_path: str | Path,
    required_fields: Iterable[str] = (),
    rejected_path: str | Path | None = None,
) -> IngestionResult:
    """Validate and ingest a local file into newline-delimited JSON.

    Valid records are written to ``output_path``. Invalid records are written to
    ``rejected_path`` with a ``_validation_errors`` property when a rejected-file
    path is supplied.
    """

    source = Path(input_path)
    output = Path(output_path)
    rejected = Path(rejected_path) if rejected_path is not None else None
    required = tuple(dict.fromkeys(field.strip() for field in required_fields if field.strip()))

    output.parent.mkdir(parents=True, exist_ok=True)
    if rejected is not None:
        rejected.parent.mkdir(parents=True, exist_ok=True)

    total = 0
    accepted = 0
    rejected_count = 0

    rejected_handle = rejected.open("w", encoding="utf-8") if rejected else None
    try:
        with output.open("w", encoding="utf-8") as output_handle:
            for record in read_records(source):
                total += 1
                errors = validate_required_fields(record, required)

                if errors:
                    rejected_count += 1
                    if rejected_handle is not None:
                        rejected_record = dict(record)
                        rejected_record["_validation_errors"] = errors
                        _write_json_line(rejected_handle, rejected_record)
                    continue

                accepted += 1
                _write_json_line(output_handle, record)
    finally:
        if rejected_handle is not None:
            rejected_handle.close()

    return IngestionResult(
        source_file=str(source),
        output_file=str(output),
        rejected_file=str(rejected) if rejected else None,
        total_records=total,
        accepted_records=accepted,
        rejected_records=rejected_count,
    )
