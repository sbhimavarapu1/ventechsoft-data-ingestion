"""Data models returned by the ingestion pipeline."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class IngestionResult:
    """Summary of a completed ingestion run."""

    source_file: str
    output_file: str
    rejected_file: str | None
    total_records: int
    accepted_records: int
    rejected_records: int

    def to_dict(self) -> dict[str, str | int | None]:
        """Return a JSON-serializable representation of the result."""

        return asdict(self)
