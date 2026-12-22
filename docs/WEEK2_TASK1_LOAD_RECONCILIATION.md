# Week 2 – Task 1: Raw Data Loading and Reconciliation

**Project:** HarvestIQ – Tapi Valley Banana Growers Co-operative Society Ltd.

**Task:** Load all twelve monthly transaction files as received, with row counts reconciling to each file.

**Status:** Initial raw load completed and independently verified.

## 1. Objective

Load all twelve monthly transaction CSV files into the raw DuckDB database while preserving the original field values and recording source-level row counts, set-aside counts, reconciliation differences, and SHA-256 checksums.

## 2. Monthly Reconciliation Results

| Source file               | Source rows | Loaded rows | Set aside | Difference |
| ------------------------- | ----------: | ----------: | --------: | ---------: |
| TVBG_register_2025_12.csv |         347 |         347 |         0 |          0 |
| TVBG_register_2026_01.csv |         383 |         383 |         0 |          0 |
| TVBG_register_2026_02.csv |         328 |         328 |         0 |          0 |
| TVBG_register_2026_03.csv |         263 |         263 |         0 |          0 |
| TVBG_register_2026_04.csv |         238 |         238 |         0 |          0 |
| TVBG_register_2026_05.csv |         231 |         231 |         0 |          0 |
| TVBG_register_2026_06.csv |         206 |         206 |         0 |          0 |
| TVBG_register_2026_07.csv |         278 |         278 |         0 |          0 |
| TVBG_register_2026_08.csv |         317 |         317 |         0 |          0 |
| TVBG_register_2026_09.csv |         353 |         353 |         0 |          0 |
| TVBG_register_2026_10.csv |         370 |         370 |         0 |          0 |
| TVBG_register_2026_11.csv |         377 |         377 |         0 |          0 |
| **Total**                 |   **3,691** |   **3,691** |     **0** |      **0** |

**Reconciliation formula:**

`Source rows = Loaded rows + Set-aside rows`

All twelve files have a reconciliation difference of zero.

## 3. Database Verification

Database: `data/processed/harvestiq_raw.duckdb`

Tables:

- `raw_transactions`: loaded source records.
- `raw_set_aside`: records set aside with reasons, if any.

An independent DuckDB query confirmed:

- Total records in `raw_transactions`: 3,691
- Total records in `raw_set_aside`: 0

The per-file database counts also matched the source inventory.

## 4. File Integrity Verification

SHA-256 checksums were calculated before and after loading each source file.

**Result:** All twelve files returned `checksum_match = True`. The before and after hashes were identical for every file, confirming that the loading process did not modify the source CSV files.

Detailed checksum evidence is available in `reports/raw_load_log.csv`.

## 5. Implementation and Reproducibility

The loading process is implemented in `raw_load.py`.

Run from the repository root:

```bash
python raw_load.py
```

The script:

1. Reads the twelve monthly CSV files from `data/raw/`.
2. Records source row counts and SHA-256 checksums.
3. Loads valid records into DuckDB.
4. Records any set-aside records and their reasons.
5. Reconciles source, loaded, and set-aside row counts.
6. Verifies source-file checksums after loading.
7. Generates `reports/raw_load_log.csv`.

## 6. Privacy and Data Handling

- Original client CSV files remain local and are excluded from version control.
- The processed DuckDB database remains local and is excluded from version control.
- The committed load log contains filenames, counts, reasons, and checksums, not transaction-level personal information.
- No farmer names or mobile numbers are included in this documentation.

## 7. Scope and Limitations

This task verifies raw loading, row-count reconciliation, and source-file integrity. It does not establish that every transaction is valid, unique, complete, or suitable for analysis. Data-quality checks and business-rule validation are separate activities.

**Conclusion:** All twelve monthly files were loaded successfully. The total of 3,691 source rows reconciles to 3,691 loaded rows, with zero set-aside rows and matching SHA-256 checksums for all source files.
