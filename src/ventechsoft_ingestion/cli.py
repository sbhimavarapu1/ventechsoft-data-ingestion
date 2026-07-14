"""Command-line interface for local batch ingestion."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence

from .pipeline import ingest_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate CSV/JSON/JSONL data and write accepted records as JSONL."
    )
    parser.add_argument("input", help="Path to a .csv, .json, or .jsonl input file")
    parser.add_argument("output", help="Path for accepted JSONL records")
    parser.add_argument(
        "--required",
        default="",
        help="Comma-separated required field names, for example: id,email",
    )
    parser.add_argument(
        "--rejected",
        help="Optional path for rejected JSONL records and validation errors",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    required_fields = [item.strip() for item in args.required.split(",") if item.strip()]

    try:
        result = ingest_file(
            input_path=args.input,
            output_path=args.output,
            required_fields=required_fields,
            rejected_path=args.rejected,
        )
    except (FileNotFoundError, OSError, ValueError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, indent=2))
        return 1

    print(json.dumps({"status": "completed", **result.to_dict()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
