# Public Market Data Findings

**Project:** HarvestIQ – Phase 1  
**Source:** data.gov.in  
**Required period:** 1 December 2025 – 30 November 2026

## 1. Dataset validation

- Total records: 299
- Distinct calendar dates across dataset: 216
- Invalid dates: 0
- Records outside required period: 0
- Duplicate market-date combinations: 0

## 2. Market-label coverage

| Market label                      | Records | First available date | Last available date | Missing calendar dates |
| --------------------------------- | ------: | -------------------- | ------------------- | ---------------------: |
| APMC Yawal (two spaces in source) |      83 | 1 Aug 2026           | 30 Nov 2026         |                    282 |
| APMC Yawal                        |     112 | 1 May 2026           | 2 Sep 2026          |                    253 |
| Jalgaon APMC                      |      20 | 1 Dec 2025           | 13 Jan 2026         |                    345 |
| Yawal APMC                        |      84 | 1 Dec 2025           | 24 Jun 2026         |                    281 |

## 3. Interpretation

- Only the `Jalgaon APMC` label directly matches one of the required market names.
- No records are labelled APMC Raver.
- The three Yawal labels have not been verified or mapped to either required market.
- Missing calendar dates include possible non-trading days. They must not be treated as confirmed missing trading-day observations.
- Arrival quantities are not available in this dataset.

## 4. Supporting reports

- `reports/market_coverage_summary.csv`
- `reports/market_missing_dates.csv`

## 5. Conclusion

The downloaded dataset provides supplementary Banana price observations, including 20 records labelled Jalgaon APMC. It does not provide Raver observations or arrival quantities and does not establish complete daily coverage for the required markets.

Further market-name verification and reconciliation with the client-provided market data are required before using these observations in approved benchmarks.
