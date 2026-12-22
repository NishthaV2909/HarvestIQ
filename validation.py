
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
RULES_FILE = ROOT / "validation_rules.csv"
REPORT_DIR = ROOT / "reports"
REPORT_FILE = REPORT_DIR / "validation_report.csv"

EXPECTED_COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "PARTY_NAME",
    "MOBILE", "VILLAGE", "VARIETY", "GRADE", "QTY", "UNIT",
    "RATE", "AMOUNT", "MARKET", "PAY_DATE", "REMARKS",
    "REJECT_KG", "CONTAINER"
]

DATE_MIN = pd.Timestamp("2025-12-01")
DATE_MAX = pd.Timestamp("2026-11-30")


def is_valid_date(value, check_period=False):
    value = str(value).strip()

    if not value:
        return False

    formats = [
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%Y-%m-%d",
        "%d-%b-%y",
        "%d-%b-%Y",
        "%d/%m/%y",
        "%d-%m-%y"
    ]

    parsed = None

    for date_format in formats:
        try:
            parsed = pd.to_datetime(
                value,
                format=date_format,
                errors="raise"
            )
            break
        except (ValueError, TypeError):
            continue

    if parsed is None:
        return False

    if check_period:
        return DATE_MIN <= parsed <= DATE_MAX

    return True


def validate_column(column, values, missing_allowed):
    values = values.astype(str).str.strip()
    present = values.ne("")

    if missing_allowed == "NO":
        valid = present.copy()
    else:
        valid = pd.Series(True, index=values.index)

    if column in ["TXN_NO", "TYPE", "PARTY_NAME",
                  "VARIETY", "GRADE"]:
        return valid

    if column in ["PARTY_CODE", "MOBILE", "VILLAGE",
                  "MARKET", "REMARKS", "CONTAINER"]:
        return valid

    if column == "TXN_DATE":
        date_valid = values.apply(
            lambda x: is_valid_date(x, check_period=True)
            if x else False
        )
        return valid & date_valid

    if column == "PAY_DATE":
        date_valid = values.apply(
            lambda x: is_valid_date(x)
            if x else True
        )
        return valid & date_valid

    if column in ["QTY", "RATE", "AMOUNT"]:
        numeric = pd.to_numeric(values, errors="coerce")

        if column in ["QTY", "RATE"]:
            condition = numeric.gt(0)
        else:
            condition = numeric.ge(0)

        return valid & condition.fillna(False)

    if column == "UNIT":
        return valid & values.isin(["Qtl", "Kg", "Cartons"])

    if column == "REJECT_KG":
        def check_rejection(value):
            if not value:
                return True

            if value.endswith("%"):
                try:
                    percentage = float(value[:-1].strip())
                    return 0 <= percentage <= 100
                except ValueError:
                    return False

            try:
                return float(value) >= 0
            except ValueError:
                return False

        return valid & values.apply(check_rejection)

    return pd.Series(False, index=values.index)


def run_validation():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    rules = pd.read_csv(RULES_FILE, dtype=str).fillna("")
    files = sorted(RAW_DIR.glob("*.csv"))

    if len(files) != 12:
        raise ValueError(
            f"Expected 12 monthly files, found {len(files)}."
        )

    if rules["column_name"].tolist() != EXPECTED_COLUMNS:
        raise ValueError(
            "Validation rules must contain all 18 columns "
            "in the expected source order."
        )

    report = []
    overall_failed = False

    for file in files:
        print(f"\nValidating: {file.name}")

        data = pd.read_csv(
            file,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig"
        )

        if list(data.columns) != EXPECTED_COLUMNS:
            raise ValueError(
                f"Column schema mismatch in {file.name}."
            )

        for _, rule in rules.iterrows():
            column = rule["column_name"]
            missing_allowed = rule["missing_allowed"].strip().upper()

            if missing_allowed not in ["YES", "NO"]:
                raise ValueError(
                    f"Invalid missing_allowed setting for {column}."
                )

            result = validate_column(
                column,
                data[column],
                missing_allowed
            )

            failed_rows = int((~result).sum())
            checked_rows = len(data)
            status = "PASS" if failed_rows == 0 else "FAIL"

            if status == "FAIL":
                overall_failed = True

            print(
                f"{column}: {status} "
                f"({failed_rows} failures)"
            )

            report.append({
                "source_file": file.name,
                "column_name": column,
                "validation_rule": rule["validation_rule"],
                "rows_checked": checked_rows,
                "failed_rows": failed_rows,
                "status": status
            })

    report_df = pd.DataFrame(report)
    report_df.to_csv(REPORT_FILE, index=False)

    print("\nValidation summary")
    print("------------------")
    print("Files checked:", len(files))
    print("Columns checked:", len(EXPECTED_COLUMNS))
    print("Total checks:", len(report_df))
    print("Passed:", (report_df["status"] == "PASS").sum())
    print("Failed:", (report_df["status"] == "FAIL").sum())
    print("Report:", REPORT_FILE.relative_to(ROOT))

    if overall_failed:
        raise ValueError(
            "Validation failed. Review validation_report.csv "
            "before continuing the load."
        )

    print("\nAll validation checks passed.")


if __name__ == "__main__":
    run_validation()
