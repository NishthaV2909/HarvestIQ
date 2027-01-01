# Public Market Data Source Note

**Project:** HarvestIQ – Phase 1  
**Dataset:** Tapi Valley Banana Growers Co-operative Society Ltd.  
**Commodity:** Banana  
**Required Markets:** APMC Raver and Jalgaon APMC  
**Required Period:** 1 December 2025 – 30 November 2026

## 1. Objective

Collect daily wholesale minimum, maximum and modal prices, along with daily arrivals, for Banana at APMC Raver and Jalgaon APMC using the approved Agmarknet public-data sources.

The purpose of this note is to document the public market-data sources investigated, the downloaded data available, the acquisition limitations and the remaining data gaps.

## 2. Sources Investigated

| Source                                         | Investigation result                                                                                  |
| ---------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| AGMARKNET – Market Wise Price & Arrival Report | Banana was not available in the tested commodity dropdown.                                            |
| data.gov.in – Variety-wise Daily Market Prices | Downloaded and inspected a CSV containing 299 Banana price records for Maharashtra, Jalgaon district. |
| e-NAM                                          | Interactive dropdowns were not functioning during the investigation.                                  |
| MSAMB – Arrival and Prices Information         | APMC Raver was not found in the available APMC list.                                                  |
| CEDA Agri-Market Data                          | Banana returned no results for Maharashtra, including with all districts selected.                    |

### 2.1 data.gov.in Dataset Findings

A Banana price dataset was downloaded from data.gov.in and preserved in:

`data/market_raw/data_gov_in_banana_2025-12_to_2026-11.csv`

**Source URL:** https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity

**Download date:** 30 December 2026 (based on file metadata and recollection; exact download time not independently verified).

**Verified dataset summary:**

| Attribute                          |                            Finding |
| ---------------------------------- | ---------------------------------: |
| Total records                      |                                299 |
| Date range                         | 1 December 2025 – 30 November 2026 |
| Unique dates across the dataset    |                                216 |
| Invalid dates                      |                                  0 |
| Records outside required period    |                                  0 |
| Duplicate market-date combinations |                                  0 |
| Commodity                          |                             Banana |
| State                              |                        Maharashtra |
| District                           |                            Jalgaon |
| Minimum price                      |                          Available |
| Maximum price                      |                          Available |
| Modal price                        |                          Available |
| Arrival quantity                   |                      Not available |
| APMC Raver records                 |                      Not available |

**Market-wise record distribution and date coverage:**

| Market label in downloaded CSV    | Records | First date      | Last date        |
| --------------------------------- | ------: | --------------- | ---------------- |
| APMC Yawal (two spaces in source) |      83 | 1 August 2026   | 30 November 2026 |
| APMC Yawal                        |     112 | 1 May 2026      | 2 September 2026 |
| Jalgaon APMC                      |      20 | 1 December 2025 | 13 January 2026  |
| Yawal APMC                        |      84 | 1 December 2025 | 24 June 2026     |
| **Total**                         | **299** |                 |                  |

The three Yawal spellings are potential market-name variants. They have not been mapped or treated as equivalent to one another, APMC Raver or Jalgaon APMC. Market-name mapping requires verification before these records can be used as an approved benchmark.

**Coverage analysis:**

The coverage script generated the following reports:

- `reports/market_coverage_summary.csv`
- `reports/market_missing_dates.csv`

The script compared each market label against every calendar date in the required period, 1 December 2025 to 30 November 2026.

| Market label                      | Records | Distinct dates | Missing calendar dates |
| --------------------------------- | ------: | -------------: | ---------------------: |
| APMC Yawal (two spaces in source) |      83 |             83 |                    282 |
| APMC Yawal                        |     112 |            112 |                    253 |
| Jalgaon APMC                      |      20 |             20 |                    345 |
| Yawal APMC                        |      84 |             84 |                    281 |

These missing-date counts represent calendar dates without a record in the downloaded dataset. They do not establish that the market was open or that a report should have been available on every such date. They must not be interpreted as confirmed missing trading-day records.

The verification checks found:

- No invalid dates in the downloaded market-price records.
- No records outside the required period.
- No duplicate market-date combinations.
- 216 distinct calendar dates represented across the full dataset.

The Yawal market labels and their relationship to the required markets remain unverified.

## 3. Client Clarification – 30 December 2026

Prashant Mahajan, Secretary of Tapi Valley Banana Growers Co-operative Society Ltd., confirmed that no additional historical daily arrival records for APMC Raver are available beyond the data already supplied to the team.

The team was instructed to:

- Work with the available data.
- Use Jalgaon for a day when Raver has no data, following the established business rules.
- Record remaining gaps in the decision log, including the affected dates.
- Make incomplete coverage visible to the Board.

This clarification does not authorise inventing missing market prices or arrival quantities.

## 4. Data Handling Rules

- Preserve downloaded public data exactly as received.
- Do not manually edit or fabricate market prices or arrivals.
- Record the source, download date, market-name mapping and acquisition method.
- Identify missing dates separately for each required market.
- Do not silently substitute or interpolate missing values.
- Use Jalgaon as the procurement benchmark market only when Raver has no data for that day, in accordance with the confirmed business rules.
- Keep price availability and arrivals availability distinct.
- Preserve original price units and convert them through documented code rules when required.
- Retain source provenance for every market observation used in analysis.
- Do not treat unverified Yawal market labels as Raver or Jalgaon observations.
- Distinguish missing calendar dates from confirmed missing trading-day records.

## 5. Public File Integrity Verification

The original downloaded CSV was checked using the SHA-256 hashing algorithm immediately before and after executing `market_coverage.py`.

| Verification                              | SHA-256                                                            |
| ----------------------------------------- | ------------------------------------------------------------------ |
| Before cleaning/analysis script execution | `70FAFDE0834D026F105D2418305209B7C595501683CB88B9AFE53432473F0349` |
| After cleaning/analysis script execution  | `70FAFDE0834D026F105D2418305209B7C595501683CB88B9AFE53432473F0349` |

**Result:** Both checksums match. The original public CSV remained unchanged during script execution.

The script converts dates and excludes invalid dates in memory. It does not manually edit or overwrite the original raw CSV. Coverage reports are generated separately in the `reports/` directory.

No separate cleaned public CSV was generated.

## 6. Current Limitations

- The downloaded data.gov.in CSV contains no APMC Raver records.
- Only 20 records are labelled Jalgaon APMC.
- The remaining 279 records are labelled using three Yawal name variants, whose market identity requires verification.
- The CSV does not contain daily arrival quantities.
- The 299 records cover 216 distinct calendar dates, so complete daily coverage has not been established.
- The coverage reports identify calendar dates without records for each source market label; they do not establish actual trading-day gaps.
- The available Jalgaon APMC observations cover only 1 December 2025 to 13 January 2026.
- The complete daily Banana market dataset for both required markets has not been obtained from the sources investigated.
- The downloaded data cannot currently satisfy the complete public market-data requirement.

No missing prices or arrivals have been fabricated or silently substituted.

## 7. Pending Work

1. Verify the three Yawal market-name variants and determine whether any can be mapped to an approved market.
2. Confirm which downloaded observations, if any, can legitimately be used for the required market benchmarks.
3. Identify dates with no available Raver records using the available project data.
4. Identify dates with no available Jalgaon records using the available project data.
5. Document dates where neither required market has usable price data.
6. Keep arrival-data gaps separate from price-data gaps.
7. Record the final missing-date findings in the project decision log and data quality documentation.
8. Ensure that all market-data selection and fallback rules follow the client's confirmed business instructions.
9. Preserve the generated coverage reports as supporting evidence for the data-coverage assessment.

## 8. Status

**In progress – public data downloaded, inspected and coverage-checked.**

The data.gov.in CSV has 299 records across four market labels and 216 distinct calendar dates. Date validation and duplicate market-date checks passed.

Market-name verification remains pending. The dataset contains no Raver records and no arrival quantities, while the Jalgaon APMC label has only 20 records. The generated coverage reports identify missing calendar dates for each source label, but these are not confirmed trading-day gaps.

The available data does not yet satisfy the complete public market-data requirement for APMC Raver and Jalgaon APMC. Remaining gaps will be documented transparently, following the client's clarification of 30 December 2026.
