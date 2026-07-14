"""Tests for the local batch-ingestion pipeline."""

import json
import tempfile
import unittest
from pathlib import Path

from ventechsoft_ingestion.pipeline import ingest_file, read_records


class PipelineTests(unittest.TestCase):
    def test_ingests_csv_and_separates_invalid_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "customers.csv"
            output = root / "accepted.jsonl"
            rejected = root / "rejected.jsonl"
            source.write_text(
                "customer_id,name,email\n"
                "1,Ana,ana@example.com\n"
                "2,Ben,\n",
                encoding="utf-8",
            )

            result = ingest_file(
                source,
                output,
                required_fields=["customer_id", "email"],
                rejected_path=rejected,
            )

            self.assertEqual(result.total_records, 2)
            self.assertEqual(result.accepted_records, 1)
            self.assertEqual(result.rejected_records, 1)

            accepted_rows = [json.loads(line) for line in output.read_text().splitlines()]
            rejected_rows = [json.loads(line) for line in rejected.read_text().splitlines()]

            self.assertEqual(accepted_rows[0]["customer_id"], "1")
            self.assertEqual(
                rejected_rows[0]["_validation_errors"],
                ["blank required field: email"],
            )

    def test_reads_json_array(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "records.json"
            source.write_text('[{"id": 1}, {"id": 2}]', encoding="utf-8")

            self.assertEqual(list(read_records(source)), [{"id": 1}, {"id": 2}])

    def test_rejects_unsupported_file_type(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "records.txt"
            source.write_text("hello", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Unsupported input type"):
                list(read_records(source))


if __name__ == "__main__":
    unittest.main()
