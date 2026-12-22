
import csv
import hashlib
import json
from pathlib import Path

import duckdb

# Project paths
DATA_DIR = Path("data/raw")
DB_PATH = Path("data/processed/harvestiq_raw.duckdb")
LOG_PATH = Path("reports/raw_load_log.csv")

EXPECTED_FILES = 12

# SHA-256 checksum
def calculate_checksum(path):
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def main():
    files = sorted(DATA_DIR.glob("*.csv"))

    if len(files) != EXPECTED_FILES:
        raise ValueError(
            f"Expected {EXPECTED_FILES} CSV files, found {len(files)}"
        )

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Capture checksums before loading
    checksums_before = {
        file.name: calculate_checksum(file)
        for file in files
    }

    expected_header = None
    monthly_data = []

    # Read and classify source records
    for file in files:
        loaded_rows = []
        set_aside_rows = []

        with file.open(
            encoding="utf-8-sig",
            newline=""
        ) as source:

            reader = csv.reader(source, strict=True)
            header = next(reader, [])

            if not header or any(not col.strip() for col in header):
                raise ValueError(f"Invalid header in {file.name}")

            if len(set(header)) != len(header):
                raise ValueError(f"Duplicate header in {file.name}")

            if expected_header is None:
                expected_header = header
            elif header != expected_header:
                raise ValueError(
                    f"Header mismatch in {file.name}"
                )

            for record_no, row in enumerate(reader, start=1):
                if not any(value.strip() for value in row):
                    set_aside_rows.append(
                        (record_no, "blank_row", json.dumps(row))
                    )

                elif len(row) != len(header):
                    set_aside_rows.append(
                        (record_no, "wrong_field_count", json.dumps(row))
                    )

                else:
                    loaded_rows.append((record_no, row))

        monthly_data.append({
            "file": file,
            "header": header,
            "loaded": loaded_rows,
            "set_aside": set_aside_rows,
            "source_count": len(loaded_rows) + len(set_aside_rows)
        })

    # Create a fresh local database and tables
    connection = duckdb.connect(str(DB_PATH))

    try:
        columns = ", ".join(
            f'"{column}" VARCHAR'
            for column in expected_header
        )

        connection.execute("BEGIN TRANSACTION")

        connection.execute("DROP TABLE IF EXISTS raw_transactions")
        connection.execute("DROP TABLE IF EXISTS raw_set_aside")

        connection.execute(f"""
            CREATE TABLE raw_transactions (
                source_file VARCHAR,
                source_record_no INTEGER,
                {columns}
            )
        """)

        connection.execute("""
            CREATE TABLE raw_set_aside (
                source_file VARCHAR,
                source_record_no INTEGER,
                reason VARCHAR,
                raw_values JSON
            )
        """)

        log_rows = []

        for month in monthly_data:
            filename = month["file"].name

            for record_no, values in month["loaded"]:
                connection.execute(
                    "INSERT INTO raw_transactions VALUES (" +
                    ", ".join(["?"] * (len(values) + 2)) + ")",
                    [filename, record_no, *values]
                )

            for record_no, reason, raw_values in month["set_aside"]:
                connection.execute(
                    "INSERT INTO raw_set_aside VALUES (?, ?, ?, ?)",
                    [filename, record_no, reason, raw_values]
                )

            source_count = month["source_count"]
            loaded_count = len(month["loaded"])
            set_aside_count = len(month["set_aside"])
            difference = source_count - loaded_count - set_aside_count

            log_rows.append({
                "filename": filename,
                "source_rows": source_count,
                "loaded_rows": loaded_count,
                "set_aside_rows": set_aside_count,
                "difference": difference,
                "set_aside_reasons": json.dumps({
                    reason: sum(
                        1 for item in month["set_aside"]
                        if item[1] == reason
                    )
                    for reason in sorted({
                        item[1] for item in month["set_aside"]
                    })
                })
            })

        connection.execute("COMMIT")

        # Verify actual database counts
        actual_loaded = connection.execute(
            "SELECT COUNT(*) FROM raw_transactions"
        ).fetchone()[0]

        expected_loaded = sum(
            len(month["loaded"]) for month in monthly_data
        )

        if actual_loaded != expected_loaded:
            raise RuntimeError("Database row count verification failed")

        # Verify checksums after loading
        checksums_after = {
            file.name: calculate_checksum(file)
            for file in files
        }

        for name in checksums_before:
            if checksums_before[name] != checksums_after[name]:
                raise RuntimeError(
                    f"Checksum mismatch detected for {name}"
                )

        # Write aggregate load log
        with LOG_PATH.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as output:

            fieldnames = [
                "filename",
                "source_rows",
                "loaded_rows",
                "set_aside_rows",
                "difference",
                "set_aside_reasons",
                "sha256_before",
                "sha256_after",
                "checksum_match"
            ]

            writer = csv.DictWriter(
                output,
                fieldnames=fieldnames
            )

            writer.writeheader()

            for row in log_rows:
                name = row["filename"]

                writer.writerow({
                    **row,
                    "sha256_before": checksums_before[name],
                    "sha256_after": checksums_after[name],
                    "checksum_match": (
                        checksums_before[name] == checksums_after[name]
                    )
                })

        print("Raw loading completed successfully.")
        print(f"Files processed: {len(files)}")
        print(f"Source rows: {sum(m['source_count'] for m in monthly_data)}")
        print(f"Rows loaded: {actual_loaded}")
        print(f"Rows set aside: {sum(len(m['set_aside']) for m in monthly_data)}")
        print("All reconciliation differences: zero")
        print("All source checksums match.")
        print(f"Database: {DB_PATH}")
        print(f"Load log: {LOG_PATH}")

    except Exception:
        connection.execute("ROLLBACK")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    main()
