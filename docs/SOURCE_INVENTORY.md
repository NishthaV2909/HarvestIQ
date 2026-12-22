# Source Data Inventory

**Project:** HarvestIQ – Phase 1  
**Dataset:** Tapi Valley Banana Growers Co-operative Society Ltd.  
**Period:** December 2025 – November 2026

## Inventory Summary

- Monthly CSV files identified: 12
- Total data rows: 3,691
- Columns per file: 18
- Header consistency: All 12 files have matching headers and column order.

## Monthly Record Counts

| Register       | Data Rows |
| -------------- | --------: |
| December 2025  |       347 |
| January 2026   |       383 |
| February 2026  |       328 |
| March 2026     |       263 |
| April 2026     |       238 |
| May 2026       |       231 |
| June 2026      |       206 |
| July 2026      |       278 |
| August 2026    |       317 |
| September 2026 |       353 |
| October 2026   |       370 |
| November 2026  |       377 |
| **Total**      | **3,691** |

## Validation Performed

1. Verified the presence of all 12 monthly CSV files.
2. Counted logical CSV data records, excluding headers.
3. Compared the column count and header order across all files.
4. Generated `reports/source_inventory.csv` containing the monthly counts and header status.

## Limitations

This inventory verifies file availability, row counts and header consistency only. It does not establish that every individual record is valid, unique, complete or correctly classified.

No source records were modified or removed during this process.

**Output:** `reports/source_inventory.csv`
