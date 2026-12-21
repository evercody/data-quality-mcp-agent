# Data Quality Audit Report

**Target File:** `pipeline_logs.csv`  
**Audit Date:** 2026-12-18  
**Total Records Analyzed:** 15 rows (including duplicates) / 13 unique rows  

---

## Executive Summary
An audit of `pipeline_logs.csv` revealed several notable data quality issues, including exact duplicate record entries, formatting inconsistencies in date values, negative and impossible numeric metrics, and missing values in critical columns. 

---

## Detailed Findings

### 1. Duplicate Records
* **Issue:** Exact row duplicates were found in the dataset.
  * **Run ID 102 (`sales_sync`)**: Appears twice identically on `2026-12-15` (Rows 2 and 4).
  * **Run ID 109 (`customer_dim`)**: Appears twice identically on `2026-12-17` (Rows 9 and 10).
* **Impact:** Distorts pipeline execution metrics, success/failure rates, and volume counts if aggregated without deduplication.

### 2. Formatting Bugs (Inconsistent Dates)
* **Issue:** Date formatting is inconsistent across rows.
  * Most records use the ISO standard format (`YYYY-MM-DD`), e.g., `2026-12-15`.
  * **Run ID 104** (Row 5) uses `MM/DD/YYYY` format (`12/16/2026`).
* **Impact:** Can cause parsing errors, sorting issues, or time-series aggregation failures in downstream analytics.

### 3. Missing Values
* **Issue:** Missing data in mandatory or expected fields:
  * **Run ID 101** (Row 1): `error_msg` is empty for a `SUCCESS` status (acceptable), but more critically:
  * **Run ID 105** (Row 6): `rows_processed` is completely blank (`,,50,FAILED`) despite `status` being `FAILED`.
* **Impact:** Incomplete operational visibility into processing volumes when failures occur.

### 4. Impossible / Anomalous Numbers
* **Negative Duration (`duration_sec`):**
  * **Run ID 106** (Row 7): `duration_sec` is `-15`. A pipeline run cannot have a negative duration.
* **Negative Rows Processed (`rows_processed`):**
  * **Run ID 113** (Row 15): `rows_processed` is `-50`. A pipeline cannot process a negative number of rows.
* **Suspiciously High Duration:**
  * **Run ID 109** (Rows 9 & 10): `duration_sec` is `9999` with status `WARNING`. This appears to be a placeholder or flag value representing a timeout or unmeasured long-running query rather than an actual duration.

---

## Recommendations

1. **Deduplication Pipeline:** Implement a deduplication step based on `run_id` (or a composite key of `run_id`, `pipeline_name`, and `run_date`) prior to loading or reporting.
2. **Standardize Date Parsing:** Enforce ISO 8601 (`YYYY-MM-DD`) formatting at ingestion time for the `run_date` field.
3. **Data Validation Rules (Schema Constraints):**
   * Add check constraints ensuring `rows_processed >= 0`.
   * Add check constraints ensuring `duration_sec >= 0`.
4. **Error Handling:** Ensure failed pipeline runs log either a default `0` or appropriate count for `rows_processed` rather than leaving the field null.
