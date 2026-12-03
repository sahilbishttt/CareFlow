# CareFlow: dbt project

This is the dbt part of [CareFlow](../README.md). It turns the raw hospital event log in BigQuery into clean, tested, analysis-ready models.

## Model layers

| Layer | Model | Purpose |
|---|---|---|
| Staging | `stg_event_logs` | Standardises column names and types, trims text, drops rows missing a patient, activity or timestamp. |
| Intermediate | `int_patient_activity_sequence` | Adds each event's previous activity and the minutes since it, per patient. |
| Marts | `fct_activity_summary` | One row per activity: total events, distinct patients, first and last occurrence. |

Staging and intermediate models are views; marts are tables (set in `dbt_project.yml`).

The raw table is declared as a dbt source in `models/staging/sources.yml`. It is created by `src/upload_to_bigquery.py`, so run that first.

## Setup

1. **Install dependencies** from the repo root: `pip install -r requirements.txt`

2. **Authenticate with Google Cloud:**
   ```bash
   gcloud auth application-default login
   export GCP_PROJECT_ID="your-gcp-project-id"
   ```

3. **Create `~/.dbt/profiles.yml`.** It lives outside the repo on purpose, so no project details or credentials get committed:
   ```yaml
   careflow_setup:
     target: dev
     outputs:
       dev:
         type: bigquery
         method: oauth
         project: "{{ env_var('GCP_PROJECT_ID') }}"
         dataset: careflow_dbt
         location: US        # match your BigQuery dataset location
         threads: 4
   ```

4. **Build and test:**
   ```bash
   cd careflow_setup
   dbt debug    # check the connection
   dbt run
   dbt test
   ```

## Tests
`schema.yml` files in each layer check that key columns are not null and that `event_id` and `activity` are unique where expected.

## Resources
- [dbt documentation](https://docs.getdbt.com/docs/introduction)
- [dbt BigQuery setup](https://docs.getdbt.com/docs/core/connect-data-platform/bigquery-setup)
