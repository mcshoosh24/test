"""
Treasury Fiscal Data API - Daily Treasury Statement

Fetches Daily Treasury Statement (DTS) data from the U.S. Treasury Fiscal Data API
to track daily deposits and withdrawals for fiscal impulse analysis.

The DTS provides daily cash operations including:
- Deposits (inflows) to the Treasury General Account
- Withdrawals (outflows) from the Treasury General Account
- Transaction categories (tax receipts, spending, etc.)

Endpoint: /v1/accounting/dts/deposits_withdrawals_operating_cash
Dataset: https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/

Cache Configuration:
- Historical data (2023-2024) doesn't change, so we use a 7-day cache (168 hours)
- This avoids unnecessary API calls while still allowing weekly refreshes for any corrections
- Set cache_hours=0 to force fresh data
- Set cache_hours=24 (default) for daily refresh
"""

from pathlib import Path
import sys

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from Tools import get_treasury_data, raw_data_dir, get_logger

logger = get_logger(__name__)

# Cache configuration
CACHE_HOURS = 168  # 7 days (historical data doesn't change frequently)
# CACHE_HOURS = 24   # 1 day (default - use if you want daily updates)
# CACHE_HOURS = 0    # No cache (always fetch fresh - useful for testing)


def fetch_dts_deposits_withdrawals(cache_hours: int = CACHE_HOURS):
    """
    Fetch Daily Treasury Statement - Deposits and Withdrawals data.

    This table contains:
    - record_date: Daily date
    - transaction_type: "Deposits" (inflows) or "Withdrawals" (outflows)
    - transaction_catg: Category of transaction
    - transaction_today_amt: Dollar amount for that day (in millions)
    - transaction_mtd_amt: Month-to-date cumulative
    - transaction_fytd_amt: Fiscal year-to-date cumulative

    Args:
        cache_hours: How long to cache data (default: 168 hours = 7 days)
                     Set to 0 to force fresh data fetch

    Returns:
        pd.DataFrame: Daily deposits and withdrawals data
    """
    logger.info("Fetching Daily Treasury Statement - Deposits and Withdrawals...")
    logger.info("Date range: 2023-01-01 onwards (3 years for YoY analysis)")
    logger.info(f"Cache duration: {cache_hours} hours ({cache_hours/24:.1f} days)")

    # Fetch data from 2023 onwards to enable 3-year comparison
    # Using 7-day cache since historical data doesn't change
    df = get_treasury_data(
        endpoint='v1/accounting/dts/deposits_withdrawals_operating_cash',
        filters={'record_date': 'gte:2023-01-01'},
        sort=['-record_date'],
        fetch_all=True,  # Get all pages (dataset is large: ~126k records)
        cache_hours=cache_hours  # Use 7-day cache for historical data
    )

    logger.info(f"Retrieved {len(df):,} records")
    logger.info(f"Date range: {df['record_date'].min()} to {df['record_date'].max()}")
    logger.info(f"Columns: {df.columns.tolist()}")

    # Show summary statistics
    if 'transaction_type' in df.columns:
        logger.info(f"\nTransaction types:\n{df['transaction_type'].value_counts()}")

    # Save to CSV
    output_path = raw_data_dir / "dts_deposits_withdrawals.csv"
    df.to_csv(output_path, index=False)
    logger.info(f"\nSaved to: {output_path}")

    return df


def main():
    """Main function to fetch DTS data."""
    logger.info("=== Treasury Fiscal Data - Daily Treasury Statement ===\n")

    df = fetch_dts_deposits_withdrawals()

    logger.info("\n=== Data fetch completed successfully! ===")


if __name__ == "__main__":
    main()
