import csv

def load_sales(filepath: str):
    total = 0
    with open(filepath, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            val = row.get("rows_processed")
            if val is not None and val != "":
                total += int(val)
    return total