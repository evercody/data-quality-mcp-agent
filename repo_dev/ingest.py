import csv

def load_sales(filepath: str):
    total = 0
    with open(filepath, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # BUG: Crashes with ValueError when rows_processed is empty/NULL!
            total += int(row["rows_processed"])
    return total