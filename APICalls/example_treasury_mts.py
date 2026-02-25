"""
Treasury Monthly Treasury Statement (MTS) API

Fetches Monthly Treasury Statement (MTS) data from the U.S. Treasury Fiscal Data API
to track monthly receipts (revenues), outlays (spending), and deficits.

The MTS provides the official monthly budget deficit figures based on agency reporting,
not cash flows. This is the authoritative source for federal budget numbers.

Key Difference from Daily Treasury Statement (DTS):
- MTS: Receipts/Outlays basis (actual revenues and spending) - OFFICIAL DEFICIT
- DTS: Cash basis (all money in/out including financing) - NOT for deficit calculation

Endpoint: /v1/accounting/mts/mts_table_1
Dataset: https://fiscaldata.treasury.gov/datasets/monthly-treasury-statement/

Cache Configuration:
- Historical data doesn't change, so we use a 30-day cache (720 hours)
- This avoids unnecessary API calls while still allowing monthly refreshes
"""

from pathlib import Path
import sys
import pandas as pd

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from Tools import get_treasury_data, raw_data_dir, get_logger

logger = get_logger(__name__)

# Cache configuration
CACHE_HOURS = 720  # 30 days (historical MTS data doesn't change)


def fetch_mts_receipts_outlays(cache_hours: int = CACHE_HOURS):
    """
    Fetch Monthly Treasury Statement Table 1 - Summary of Receipts, Outlays, and Deficit.

    This is the OFFICIAL source for federal budget deficit figures.

    Table 1 contains:
    - record_date: Month-end date
    - record_fiscal_year: Fiscal year (Oct 1 - Sep 30)
    - record_fiscal_month: Month within fiscal year (1-12)
    - current_fytd_net_outly_amt: Fiscal year-to-date net outlays (cumulative)
    - prior_fytd_net_outly_amt: Prior fiscal year-to-date net outlays
    - current_month_net_outly_amt: Net outlays for this month
    - Classification fields for revenue vs spending categories

    Args:
        cache_hours: How long to cache data (default: 720 hours = 30 days)
                     Set to 0 to force fresh data fetch

    Returns:
        pd.DataFrame: Monthly receipts and outlays data
    """
    logger.info("Fetching Monthly Treasury Statement (MTS) - Table 1...")
    logger.info("This is the OFFICIAL source for federal deficit figures")
    logger.info("Date range: 2022-10-01 onwards (FY2023+)")
    logger.info(f"Cache duration: {cache_hours} hours ({cache_hours/24:.0f} days)")

    # Fetch MTS Table 1 from FY2023 onwards
    df = get_treasury_data(
        endpoint='v1/accounting/mts/mts_table_1',
        filters={'record_date': 'gte:2022-10-01', 'record_type_cd': 'eq:MTH'},
        sort=['-classification_id'],
        fetch_all=True,
        cache_hours=cache_hours
    )

    logger.info(f"Table 1 - Date range: {df['record_date'].min()} to {df['record_date'].max()}")
    logger.info(f"Table 1 - Columns: {df.columns.tolist()}")

    # Filter to keep only the most recent entry per record_date
    # (largest classification_id = most recent month's data for that report date)
    logger.info("\nFiltering Table 1 to most recent entry per record_date...")
    df['classification_id'] = pd.to_numeric(df['classification_id'], errors='coerce')
    df_filtered = df.loc[df.groupby('record_date')['classification_id'].idxmax()]

    logger.info(f"Filtered from {len(df):,} to {len(df_filtered):,} records")
    logger.info(f"Unique record_dates: {df_filtered['record_date'].nunique()}")

    # Save Table 1 to CSV
    output_path = raw_data_dir / "mts_table_1.csv"
    df_filtered.to_csv(output_path, index=False)
    logger.info(f"\nSaved Table 1 to: {output_path}")

    return df_filtered


def main():
    """Main function to fetch MTS data."""
    logger.info("=== Treasury Monthly Treasury Statement (MTS) ===\n")

    df_table1 = fetch_mts_receipts_outlays()

    logger.info("\n=== Data fetch completed successfully! ===")


if __name__ == "__main__":
    main()
