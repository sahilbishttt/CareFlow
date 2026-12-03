{{ config(materialized='view') }}

-- Staging layer: rename columns to snake_case, standardise types, trim
-- whitespace, and drop rows that can't be used in process analysis
-- (missing patient, activity, or timestamp).

SELECT
    CAST(Patient_ID AS STRING) AS case_id,
    CAST(Event_ID AS STRING) AS event_id,
    TRIM(Activity) AS activity,
    Event_Timestamp AS event_timestamp,
    TRIM(Department) AS department,
    TRIM(Resource) AS resource
FROM {{ source('careflow_raw', 'hospital_event_logs_full') }}
WHERE
    Patient_ID IS NOT NULL
    AND Activity IS NOT NULL
    AND Event_Timestamp IS NOT NULL
