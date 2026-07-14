"""Ventechsoft data-ingestion package."""

from .models import IngestionResult
from .pipeline import ingest_file

__all__ = ["IngestionResult", "ingest_file"]
