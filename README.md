# ventechsoft-data-ingestion

Starter data-ingestion utilities for local batch pipelines. The first module reads
CSV, JSON, JSONL, and NDJSON files, validates required fields, writes accepted records as
JSONL, and optionally saves rejected records with validation errors.

## Features

- CSV, JSON, JSONL, and NDJSON input support
- Required-field validation
- Separate accepted and rejected outputs
- Command-line interface
- Unit tests and GitHub Actions workflow
- Standard-library runtime with no third-party dependencies

## Project structure

```text
src/ventechsoft_ingestion/   Python package
tests/                       Unit tests
examples/                    Sample input data
.github/workflows/           Automated test workflow
```

## Run in GitHub Codespaces or locally

Python 3.10 or newer is required.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

Run the sample ingestion:

```bash
ventech-ingest examples/customers.csv output/customers.jsonl \
  --required customer_id,email \
  --rejected output/customers-rejected.jsonl
```

Expected summary:

```json
{
  "status": "completed",
  "total_records": 3,
  "accepted_records": 2,
  "rejected_records": 1
}
```

## Python usage

```python
from ventechsoft_ingestion import ingest_file

result = ingest_file(
    input_path="examples/customers.csv",
    output_path="output/customers.jsonl",
    required_fields=["customer_id", "email"],
    rejected_path="output/customers-rejected.jsonl",
)

print(result.to_dict())
```

## Suggested next steps

1. Add configurable type and schema validation.
2. Add Amazon S3 input/output adapters.
3. Add Kafka producers for streaming ingestion.
4. Add Spark transformations for larger batch workloads.
5. Add structured logging and operational metrics.
