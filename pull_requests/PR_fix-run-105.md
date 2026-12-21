# Pull Request: Fix ValueError in ingest.py for empty rows_processed values
**Source:** `fix-run-105` -> **Target:** `dev` (Hardcoded)

## Root Cause & Fix Summary
The ingest pipeline crashed with a ValueError when encountering empty or missing values in the 'rows_processed' column during CSV ingestion. Added a check to ensure empty or None values are skipped or handled gracefully.

## Code Diff
```diff
--- dev/ingest.py
+++ fix-run-105/ingest.py
@@ -5,6 +5,7 @@
     with open(filepath, "r") as f:
         reader = csv.DictReader(f)
         for row in reader:
-            # BUG: Crashes with ValueError when rows_processed is empty/NULL!
-            total += int(row["rows_processed"])
+            val = row.get("rows_processed")
+            if val is not None and val != "":
+                total += int(val)
     return total
```
