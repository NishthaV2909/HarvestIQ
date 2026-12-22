import csv
from pathlib import Path

DATA_DIR = Path("data/raw")
OUTPUT_FILE = Path("reports/source_inventory.csv")

files = sorted(DATA_DIR.glob("*.csv"))

if not files:
    raise FileNotFoundError("No CSV files found in data/raw")

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

expected_header = None
total_rows = 0

with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as output:
    writer = csv.writer(output)

    writer.writerow([
        "filename",
        "data_rows",
        "column_count",
        "header_status"
    ])

    for file in files:
        with file.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
            header = next(reader, [])

            if expected_header is None:
                expected_header = header

            status = (
                "MATCH"
                if header == expected_header
                else "MISMATCH"
            )

            row_count = sum(1 for _ in reader)
            total_rows += row_count

            writer.writerow([
                file.name,
                row_count,
                len(header),
                status
            ])

    writer.writerow(["TOTAL", total_rows, "", ""])

print(f"Files processed: {len(files)}")
print(f"Total data rows: {total_rows}")
print(f"Inventory saved to: {OUTPUT_FILE}")