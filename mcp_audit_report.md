# Data Quality Audit Report: pipeline_logs.csv

## Executive Summary
An automated audit of `pipeline_logs.csv` was conducted to identify data quality anomalies, structural inconsistencies, and operational risks. A total of **15 records** were analyzed. The audit revealed multiple critical data integrity issues including duplicate entries, inconsistent date formatting, negative numeric values, missing data, and anomalous execution durations.

---

## Detailed Data Quality Findings

### 1. Duplicate Records
- **Issue:** Exact duplicate rows exist in the dataset.
  - **Run ID 102 (`sales_sync`)**: Appears twice identically on `2026-12-15` (Rows 2 and 4).
  - **Run ID 109 (`customer_dim`)**: Appears twice identically on `2026-12-17` (Rows 10 and 11).
- **Impact:** Inflates processing metrics, distorts pipeline success rates and runtime averages.

### 2. Inconsistent Date Formatting
- **Issue:** Date values do not follow a uniform standard format (`YYYY-MM-DD`).
  - **Run ID 104 (`weather_ingest`)**: Uses `12/16/2026` (MM/DD/YYYY format) instead of `2026-12-16`.
- **Impact:** Downstream time-series aggregations, sorting, and partitioning will fail or misinterpret timestamps.

### 3. Missing / Null Data
- **Issue:** Critical metrics are missing (`rows_processed` is blank).
  - **Run ID 105 (`sales_sync`, Status: FAILED)**: Missing value for `rows_processed`.
- **Impact:** Incomplete operational reporting and inability to track data volume impact on failure.

### 4. Invalid Numeric Values (Outliers & Negative Values)
- **Issue:** Numeric fields contain logically impossible values.
  - **Run ID 106 (`inventory_load`, Status: SUCCESS)**: `duration_sec` is `-15` seconds. A pipeline duration cannot be negative.
  - **Run ID 113 (`customer_dim`, Status: SUCCESS)**: `rows_processed` is `-50`. Row counts cannot be negative.
- **Impact:** Corrupts performance analytics, cost tracking, and SLA calculations.

### 5. Extreme Values / Suspicious Durations
- **Issue:** Unusually high execution durations.
  - **Run ID 109 (`customer_dim`, Status: WARNING)**: `duration_sec` is `9999` seconds (~2.77 hours) for processing only 500 rows. While flagged with a warning ("Slow query threshold exceeded"), this extreme duration relative to row volume warrants investigation.

---

## Summary Table of Anomalies

| Run ID | Pipeline Name | Run Date | Issue Category | Description |
|:---|:---|:---|:---|:---|
| **102** | sales_sync | 2026-12-15 | Duplicate | Exact duplicate row in dataset |
| **104** | weather_ingest | 12/16/2026 | Format Inconsistency | Date format `MM/DD/YYYY` instead of `YYYY-MM-DD` |
| **105** | sales_sync | 2026-12-16 | Missing Value | `rows_processed` is null/blank |
| **106** | inventory_load | 2026-12-16 | Invalid Value | Negative duration (`-15` seconds) |
| **109** | customer_dim | 2026-12-17 | Duplicate | Exact duplicate row in dataset |
| **109** | customer_dim | 2026-12-17 | Extreme Value | High duration (`9999` sec) for 500 rows |
| **113** | customer_dim | 2026-12-18 | Invalid Value | Negative rows processed (`-50`) |

---

## Recommendations for Remediation
1. **Deduplication:** Implement a uniqueness constraint on `run_id` and add pre-load deduplication logic to the logging ingestion pipeline.
2. **Schema & Validation Enforcement:** Enforce ISO 8601 date standards (`YYYY-MM-DD`) at the log generation source.
3. **Data Quality Checks (Great Expectations / dbt):** Add automated validation checks before downstream consumption:
   - `rows_processed >= 0`
   - `duration_sec >= 0`
   - Non-null checks on key execution metrics (`rows_processed`, `duration_sec`, `status`).
4. **Root Cause Analysis:** Investigate why pipeline runners (Run ID 106 and 113) produced negative metrics.
