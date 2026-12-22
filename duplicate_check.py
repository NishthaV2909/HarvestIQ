
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"

DUPLICATE_REPORT = REPORT_DIR / "duplicate_rows.csv"
TEST_REPORT = REPORT_DIR / "test_rows.csv"

EXPECTED_COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "PARTY_NAME",
    "MOBILE", "VILLAGE", "VARIETY", "GRADE", "QTY", "UNIT",
    "RATE", "AMOUNT", "MARKET", "PAY_DATE", "REMARKS",
    "REJECT_KG", "CONTAINER"
]


def load_source_rows():
    frames = []

    for file in sorted(RAW_DIR.glob("*.csv")):
        data = pd.read_csv(
            file,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig"
        )

        if list(data.columns) != EXPECTED_COLUMNS:
            raise ValueError(f"Column mismatch in {file.name}")

        data["source_file"] = file.name

        # CSV row number includes the header as row 1.
        data["source_row_number"] = range(2, len(data) + 2)

        frames.append(data)

    if len(frames) != 12:
        raise ValueError(
            f"Expected 12 source files, found {len(frames)}"
        )

    return pd.concat(frames, ignore_index=True)


def find_exact_duplicates(data):
    duplicate_mask = data.duplicated(
        subset=EXPECTED_COLUMNS,
        keep=False
    )

    duplicates = data.loc[
        duplicate_mask,
        ["source_file", "source_row_number"]
    ].copy()

    duplicates["reason"] = (
        "Exact match across all 18 source columns; "
        "requires review"
    )

    return duplicates


def find_test_rows(data):
    # Search every source column for explicit TEST indicators.
    test_pattern = r"(?i)^\s*test(?:\s+entry)?\s*$"

    matches = data[EXPECTED_COLUMNS].apply(
        lambda column: column.str.contains(
            test_pattern,
            regex=True,
            na=False
        )
    )

    test_mask = matches.any(axis=1)

    test_rows = data.loc[
        test_mask,
        ["source_file", "source_row_number"]
    ].copy()

    matched_columns = matches.loc[test_mask].apply(
        lambda row: ", ".join(row.index[row].tolist()),
        axis=1
    )

    test_rows["matched_columns"] = matched_columns.values
    test_rows["reason"] = (
        "Explicit TEST or test entry indicator found; "
        "requires review"
    )

    return test_rows

def print_duplicate_summary(data):
    duplicate_mask = data.duplicated(
        subset=EXPECTED_COLUMNS,
        keep=False
    )

    extra_copies = data.duplicated(
        subset=EXPECTED_COLUMNS,
        keep="first"
    )

    print("\nExact duplicate summary")
    print("-----------------------")
    print("Extra duplicate copies:",
      int(extra_copies.sum()))
    print("Actual duplicate groups:",
      int(data.groupby(EXPECTED_COLUMNS, dropna=False)
          .filter(lambda group: len(group) > 1)
          .groupby(EXPECTED_COLUMNS, dropna=False)
          .ngroups))
    print("Rows in duplicate groups:",
          int(duplicate_mask.sum()))

def check_test_duplicate_overlap(duplicates, test_rows):
    duplicate_keys = set(
        zip(
            duplicates["source_file"],
            duplicates["source_row_number"]
        )
    )

    test_keys = set(
        zip(
            test_rows["source_file"],
            test_rows["source_row_number"]
        )
    )

    overlap = duplicate_keys.intersection(test_keys)

    print("\nOverlap summary")
    print("----------------")
    print("Test rows also flagged as duplicates:", len(overlap))
    print("Test rows not flagged as duplicates:", len(test_keys - overlap))


def summarize_duplicate_locations(data):
    grouped = data.groupby(
        EXPECTED_COLUMNS,
        dropna=False
    )

    duplicate_groups = grouped.filter(
        lambda group: len(group) > 1
    )

    locations = duplicate_groups.groupby(
        EXPECTED_COLUMNS,
        dropna=False
    )["source_file"].agg(list)

    within_month = 0
    across_months = 0

    for files in locations:
        if len(set(files)) == 1:
            within_month += 1
        else:
            across_months += 1

    print("\nDuplicate location summary")
    print("--------------------------")
    print("Groups within one monthly file:", within_month)
    print("Groups across multiple files:", across_months)

def create_exclusion_review(duplicates, test_rows):
    duplicate_review = duplicates[
        ["source_file", "source_row_number", "reason"]
    ].copy()

    duplicate_review["classification"] = "EXACT_DUPLICATE"

    test_review = test_rows[
        ["source_file", "source_row_number", "reason"]
    ].copy()

    test_review["classification"] = "POTENTIAL_TEST"

    review = pd.concat(
        [duplicate_review, test_review],
        ignore_index=True
    )

    review["review_status"] = "PENDING_REVIEW"

    review = review[
        [
            "source_file",
            "source_row_number",
            "classification",
            "reason",
            "review_status"
        ]
    ]

    review = review.sort_values(
        ["source_file", "source_row_number"]
    )

    output_file = REPORT_DIR / "exclusion_review.csv"
    review.to_csv(output_file, index=False)

    print("\nExclusion review register")
    print("-------------------------")
    print("Total flagged rows:", len(review))
    print("Exact duplicates:",
          (review["classification"] == "EXACT_DUPLICATE").sum())
    print("Potential test rows:",
          (review["classification"] == "POTENTIAL_TEST").sum())
    print("Review status: PENDING_REVIEW")
    print("Report:", output_file.relative_to(ROOT))


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    data = load_source_rows()
    summarize_duplicate_locations(data)
    print_duplicate_summary(data)

    duplicates = find_exact_duplicates(data)
    test_rows = find_test_rows(data)

    create_exclusion_review(duplicates, test_rows)

    duplicates.to_csv(DUPLICATE_REPORT, index=False)
    test_rows.to_csv(TEST_REPORT, index=False)

    check_test_duplicate_overlap(duplicates, test_rows)

    print("\nDuplicate and test-row review")
    print("-----------------------------")
    print("Source rows scanned:", len(data))
    print("Exact duplicate rows flagged:", len(duplicates))
    print("Potential test rows flagged:", len(test_rows))

    print("\nReports generated:")
    print(DUPLICATE_REPORT.relative_to(ROOT))
    print(TEST_REPORT.relative_to(ROOT))

    print("\nNo source records were modified or deleted.")


if __name__ == "__main__":
    main()
