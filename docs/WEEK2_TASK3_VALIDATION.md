# Week 2 – Task 3: Load and Validate Files

**Project:** HarvestIQ – Phase 1: Data Foundation and Market Analytics  
**Client:** Tapi Valley Banana Growers Co-operative Society Ltd.  
**Team:** Team 14  
**Status:** Validation and detection completed; exclusion review pending  
**Last Updated:** 22 December 2026

---

## 1. Objective

The objective of this task was to validate the 12 monthly source registers, define validation rules for all 18 columns, identify exact duplicate records and potential test entries, and generate review reports.

Original source files were preserved. No records were automatically deleted or excluded.

## 2. Source Data

| Item              |                        Result |
| ----------------- | ----------------------------: |
| Monthly CSV files |                            12 |
| Total source rows |                         3,691 |
| Columns per file  |                            18 |
| Reporting period  | December 2025 – November 2026 |

All 12 files were checked against the expected 18-column schema.

## 3. Column Validation

A separate `validation_rules.csv` file was created with one validation rule for every source column.

The rules cover:

- Required and optional fields.
- Date validity and transaction date period.
- Numeric checks for quantity, rate and amount.
- Permitted unit values.
- Rejection quantity and percentage formats.
- Optional text fields.

Missing values in optional columns were permitted according to the defined rules.

### Validation Results

| Metric          | Result |
| --------------- | -----: |
| Files checked   |     12 |
| Columns checked |     18 |
| Total checks    |    216 |
| Passed          |    216 |
| Failed          |      0 |

All validation checks passed.

The validation results are stored in `reports/validation_report.csv`.

## 4. Exact Duplicate Detection

Duplicate detection was performed by comparing all 18 source columns.

Repeated transaction numbers alone were not considered sufficient evidence of duplication.

### Results

| Metric                                          | Count |
| ----------------------------------------------- | ----: |
| Exact duplicate groups                          |    50 |
| Rows belonging to duplicate groups              |   101 |
| Extra duplicate copies beyond first occurrences |    51 |
| Groups within the same monthly file             |    50 |
| Groups across different monthly files           |     0 |

All 101 flagged rows were retained in the duplicate review report for further examination.

## 5. Potential Test-Row Detection

The source files were searched for explicit `TEST` and `test entry` indicators.

All 16 potential test rows were identified through the `PARTY_NAME` column.

| Metric                          | Count |
| ------------------------------- | ----: |
| Potential test rows             |    16 |
| Rows also flagged as duplicates |     0 |
| Rows not flagged as duplicates  |    16 |

These rows are classified as potential test entries and remain pending review.

## 6. Combined Review Register

A consolidated review register was generated at:

`reports/exclusion_review.csv`

It contains 117 flagged rows:

| Classification             |    Rows |
| -------------------------- | ------: |
| Exact duplicate candidates |     101 |
| Potential test rows        |      16 |
| **Total**                  | **117** |

Each entry contains:

- Source filename.
- Original CSV row number.
- Classification.
- Reason for flagging.
- Review status.

All entries currently have the status `PENDING_REVIEW`.

No records have been automatically removed from the source data.

## 7. Privacy and Data Handling

- Original monthly CSV files were not modified.
- Personal names and mobile numbers were not included in validation or review reports.
- Reports contain source references, row numbers, classifications, reasons and validation counts.
- No source records were deleted or silently altered.

## 8. Files Generated

| File                            | Purpose                                             |
| ------------------------------- | --------------------------------------------------- |
| `validation.py`                 | Executes column-level validation                    |
| `validation_rules.csv`          | Defines validation rules for all 18 columns         |
| `reports/validation_report.csv` | Stores validation results                           |
| `duplicate_check.py`            | Identifies exact duplicates and potential test rows |
| `reports/duplicate_rows.csv`    | Lists exact duplicate candidates                    |
| `reports/test_rows.csv`         | Lists potential test entries                        |
| `reports/exclusion_review.csv`  | Consolidated review register                        |

## 9. Conclusion

The 12 monthly source registers, containing 3,691 rows and 18 columns, passed all defined validation checks.

All 216 column-level validation checks passed. Duplicate detection identified 50 exact duplicate groups containing 101 rows (51 extra copies beyond the first occurrences). A further 16 potential test rows were identified.

A combined review register containing all 117 flagged rows was generated. All flagged records remain pending review and confirmation. No records were automatically excluded, deleted, or modified.

**Task 3 validation and detection activities are complete. Final exclusion decisions remain pending review and client confirmation.**
**Task 3 validation and detection activities are complete. Final exclusion decisions remain pending review and confirmation.**
