
import pandas as pd
from pathlib import Path

INPUT_FILE = Path(
    "data/market_raw/data_gov_in_banana_2025-12_to_2026-11.csv"
)

OUTPUT_DIR = Path("reports")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

START_DATE = "2025-12-01"
END_DATE = "2026-11-30"

df = pd.read_csv(INPUT_FILE)

df["Arrival_Date"] = pd.to_datetime(
    df["Arrival_Date"],
    dayfirst=True,
    errors="coerce"
)

df = df.dropna(subset=["Arrival_Date"])

all_dates = pd.date_range(START_DATE, END_DATE, freq="D")

coverage = []
missing = []

for market in sorted(df["Market"].dropna().unique()):

    market_df = df[df["Market"] == market]

    available_dates = set(
        market_df["Arrival_Date"].dt.normalize()
    )

    missing_dates = [
        date for date in all_dates
        if date not in available_dates
    ]

    coverage.append({
        "market_label": market,
        "records": len(market_df),
        "distinct_dates": len(available_dates),
        "first_date": min(available_dates).date(),
        "last_date": max(available_dates).date(),
        "missing_calendar_dates": len(missing_dates)
    })

    for date in missing_dates:
        missing.append({
            "market_label": market,
            "missing_date": date.date()
        })

coverage_df = pd.DataFrame(coverage)
missing_df = pd.DataFrame(missing)

coverage_df.to_csv(
    OUTPUT_DIR / "market_coverage_summary.csv",
    index=False
)

missing_df.to_csv(
    OUTPUT_DIR / "market_missing_dates.csv",
    index=False
)

print("\nMARKET COVERAGE SUMMARY")
print(coverage_df.to_string(index=False))

print("\nTOTAL MISSING CALENDAR DATES")
print(missing_df.groupby("market_label").size().to_string())

print("\nReports generated:")
print("reports/market_coverage_summary.csv")
print("reports/market_missing_dates.csv")
