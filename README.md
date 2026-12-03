# CareFlow: Clinical Pathway Process Mining

I built CareFlow to practise an end-to-end analytics workflow on a realistic problem: **where do patients get stuck or sent back in a hospital visit?** It generates a hospital event log, uploads it to BigQuery, models it with dbt, runs process mining with PM4Py, and presents the results in a Streamlit dashboard.

> **Data note:** all data is simulated. No real patient information is used.

## Key findings (committed dataset)



| Metric | Value |
|---|---|
| Events analysed | 1,209 |
| Unique patients | 200 |
| Distinct activities | 7 |
| Patients with repeated triage | 27 (13.5% of patients) |

Repeated triage is a useful rework signal: those patients went back through a step they had already completed. The data shows *that* it happened, not *why*.

## Dashboard preview

![Overview](docs/overview.png)

![Discovered process map](docs/process-map.png)

![Triage rework](docs/triage-rework.png)

## How it fits together

```
data/raw/hospital_event_logs.csv        raw event log (Patient_ID, Activity, Event_Timestamp, ...)
        |
        |-- src/generate_event_logs.py       simulate the log
        |-- src/upload_to_bigquery.py        load it into BigQuery
        |         |
        |         v
        |   careflow_setup/ (dbt)
        |     staging/        stg_event_logs                  clean + standardise
        |     intermediate/   int_patient_activity_sequence   previous activity + time gaps
        |     marts/          fct_activity_summary            per-activity metrics
        |
        |-- process_mining/analysis.py       process discovery + activity counts
        |-- process_mining/triage_rework.py  repeated-triage detection
        |         |
        |         v
        |   process_mining/outputs/          CSVs + process_map.png
        v
src/main.py                              Streamlit dashboard
```

### 1. Event log generation (`src/generate_event_logs.py`)
Simulates 200 patients moving through Registration, Triage, Doctor Consultation, Laboratory Test, X-Ray, Treatment and Discharge. Repeated Triage and Doctor Consultation steps are injected for a subset of patients so there is real rework to find. A fixed random seed keeps runs reproducible.

### 2. BigQuery upload (`src/upload_to_bigquery.py`)
Loads the CSV into BigQuery with an explicit schema. Your project ID is read from an environment variable, so nothing private is stored in the repo.

### 3. dbt models (`careflow_setup/`)
- **Staging:** `stg_event_logs` renames columns, trims text, casts IDs and drops incomplete rows.
- **Intermediate:** `int_patient_activity_sequence` uses window functions to attach each event's previous activity and the minutes since it, which is the foundation for bottleneck and rework analysis.
- **Marts:** `fct_activity_summary` gives event counts, distinct patients and first/last occurrence per activity.

Not-null and unique tests are defined in the `schema.yml` files.

### 4. Process mining (`process_mining/`)
- `analysis.py` normalises the log to PM4Py's format, discovers a process model with the Inductive Miner, and saves the process map and activity frequencies.
- `triage_rework.py` flags every patient with more than one triage event.

Outputs are written to `process_mining/outputs/`.

### 5. Dashboard (`src/main.py`)
A Streamlit app with pages for an overview, the process map, activity analysis, triage rework, and a per-patient event log explorer.

## Running it

**Prerequisites:** Python 3.10+, and [Graphviz](https://graphviz.org/download/) installed on your system (PM4Py needs it to draw the process map).

```bash
git clone https://github.com/sahilbishttt/CareFlow.git
cd CareFlow
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

**Process mining and dashboard (no cloud account needed):**

```bash
python process_mining/analysis.py
python process_mining/triage_rework.py
streamlit run src/main.py
```

**BigQuery and dbt (needs a Google Cloud project):**

```bash
gcloud auth application-default login
export GCP_PROJECT_ID="your-gcp-project-id"

python src/upload_to_bigquery.py

cd careflow_setup
dbt run
dbt test
```

See [`careflow_setup/README.md`](careflow_setup/README.md) for the dbt `profiles.yml` setup.

**Optional:** `python src/generate_event_logs.py` regenerates the event log. It overwrites `data/raw/hospital_event_logs.csv`, so the results above will change.

## Tech stack
Python, pandas, PM4Py, Streamlit, Google BigQuery, dbt, SQL.

## About me
I'm Sahil Bisht, and I built this as a data analytics portfolio project.
GitHub: [sahilbishttt](https://github.com/sahilbishttt)

## Ideas for next steps
- Add dbt tests for activity ordering (e.g. Discharge is always last).
- Analyse time between steps with `int_patient_activity_sequence` to find bottlenecks.
- Compare departments and resources once the data reflects realistic staffing.
