"""Upload the raw hospital event log to Google BigQuery.

This is the bridge between the local CSV (data/raw/hospital_event_logs.csv)
and the dbt models, which read the table created here.

Configuration (environment variables, so nothing private lives in the repo):
    GCP_PROJECT_ID      required - your Google Cloud project ID
    BQ_DATASET_ID       optional - defaults to "careflow_dataset"
    BQ_TABLE_ID         optional - defaults to "hospital_event_logs_full"

Authentication uses Application Default Credentials. Run this once first:
    gcloud auth application-default login

Usage:
    export GCP_PROJECT_ID="your-gcp-project-id"
    python src/upload_to_bigquery.py
"""

import os
from pathlib import Path

from google.cloud import bigquery

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "hospital_event_logs.csv"

DATASET_ID = os.getenv("BQ_DATASET_ID", "careflow_dataset")
TABLE_ID = os.getenv("BQ_TABLE_ID", "hospital_event_logs_full")

# Explicit schema so BigQuery doesn't guess types from the CSV.
SCHEMA = [
    bigquery.SchemaField("Patient_ID", "STRING"),
    bigquery.SchemaField("Event_ID", "STRING"),
    bigquery.SchemaField("Activity", "STRING"),
    bigquery.SchemaField("Event_Timestamp", "TIMESTAMP"),
    bigquery.SchemaField("Department", "STRING"),
    bigquery.SchemaField("Resource", "STRING"),
]


def main():
    project_id = os.getenv("GCP_PROJECT_ID")
    if not project_id:
        raise EnvironmentError(
            "GCP_PROJECT_ID is not set. Run: export GCP_PROJECT_ID='your-gcp-project-id'"
        )

    if not CSV_FILE.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_FILE}")

    client = bigquery.Client(project=project_id)
    table_ref = f"{project_id}.{DATASET_ID}.{TABLE_ID}"

    # WRITE_TRUNCATE makes the upload idempotent: re-running replaces the table.
    job_config = bigquery.LoadJobConfig(
        schema=SCHEMA,
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )

    print("Uploading CareFlow event logs to BigQuery...")

    with open(CSV_FILE, "rb") as csv_file:
        load_job = client.load_table_from_file(
            csv_file, table_ref, job_config=job_config
        )
    load_job.result()  # wait for the load job to finish

    table = client.get_table(table_ref)

    print("\nUpload successful!")
    print(f"Table: {table_ref}")
    print(f"Total rows uploaded: {table.num_rows}")
    print(f"Total columns: {len(table.schema)}")


if __name__ == "__main__":
    main()
