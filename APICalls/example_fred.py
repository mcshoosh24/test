"""
FRED (Federal Reserve Economic Data) API Data Fetcher

Downloads economic data from the St. Louis Federal Reserve FRED database.
Demonstrates how to use the gm-data-tools FRED functions for various
data collection methods including single series, multiple series, and table data.
"""

from pathlib import Path
import sys

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from Tools import get_logger, raw_data_dir, get_fred_series, get_multiple_series, get_real_rates, get_data_from_table

logger = get_logger(__name__)


def fetch_gdp_data():
    """
    PURPOSE: Demonstrates fetching a single FRED series using get_fred_series()

    EDIT THESE: Change the series ID, series name, and output filename for your data
    """
    logger.info("Fetching GDP data...")
    gdp_data = get_fred_series('GDP', 'gdp_billions', index_dates=True)  # EDIT: Change series ID and name
    gdp_data.to_csv(raw_data_dir / "gdp_data.csv")  # EDIT: Change output filename
    print(f"GDP Data shape: {gdp_data.shape}")
    return gdp_data


def fetch_economic_indicators():
    """
    PURPOSE: Demonstrates fetching multiple FRED series at once using get_multiple_series()

    EDIT THESE: Modify the dictionary with your desired series IDs and column names
    """
    logger.info("Fetching key economic indicators...")
    key_indicators = {
        'UNRATE': 'unemployment_rate',      # EDIT: Add/remove series as needed
        'CPIAUCSL': 'consumer_price_index',  # EDIT: Change column names as desired
        'FEDFUNDS': 'federal_funds_rate',    # EDIT: Series ID : Column Name
        'GDPC1': 'real_gdp'                 # EDIT: Format is 'FRED_ID': 'your_column_name'
    }
    indicators_data = get_multiple_series(key_indicators)
    indicators_data.to_csv(raw_data_dir / "key_economic_indicators.csv")  # EDIT: Change filename
    print(f"Economic Indicators shape: {indicators_data.shape}")
    return indicators_data


def fetch_unemployment_change():
    """
    PURPOSE: Demonstrates applying percent change transformations to FRED data

    EDIT THESE: Change series, transformation period, and output filename
    """
    logger.info("Fetching unemployment rate with YoY change...")
    unemployment_change = get_fred_series(
        series='UNRATE',                    # EDIT: Change to your desired series
        series_name='unemployment_yoy_change',  # EDIT: Change column name
        change=12,  # EDIT: Change period (12=YoY, 1=MoM, 4=QoQ)
        index_dates=True
    )
    unemployment_change.to_csv(raw_data_dir / "unemployment_yoy_change.csv")  # EDIT: Change filename
    print(f"Unemployment YoY Change shape: {unemployment_change.shape}")
    return unemployment_change


def fetch_treasury_monthly():
    """
    PURPOSE: Demonstrates frequency conversion of FRED data (e.g., daily to monthly)

    EDIT THESE: Change series, frequency, aggregation method, and output filename
    """
    logger.info("Fetching daily treasury rate converted to monthly...")
    treasury_monthly = get_fred_series(
        series='DGS10',                     # EDIT: Change to your desired series
        series_name='treasury_10y_monthly', # EDIT: Change column name
        convert=('M', 'mean'),  # EDIT: ('D','W','M','Q','A') and ('first','last','mean','median','min','max','sum')
        index_dates=True
    )
    treasury_monthly.to_csv(raw_data_dir / "treasury_10y_monthly.csv")  # EDIT: Change filename
    print(f"Treasury Monthly shape: {treasury_monthly.shape}")
    return treasury_monthly


def fetch_unemployment_claims_table():
    """
    PURPOSE: Demonstrates fetching entire FRED release tables using get_data_from_table()

    EDIT THESE: Change release_id and element_id for your desired table
    Find table IDs at: https://fred.stlouisfed.org/releases
    """
    logger.info("Fetching unemployment claims table data...")
    unemployment_claims = get_data_from_table(
        release_id=180,    # EDIT: Change to your desired release ID
        element_id=258888  # EDIT: Change to your desired element ID
    )
    if not unemployment_claims.empty:
        unemployment_claims.to_csv(raw_data_dir / "unemployment_claims.csv")  # EDIT: Change filename
        print(f"Unemployment Claims shape: {unemployment_claims.shape}")
        return unemployment_claims
    else:
        logger.warning("No unemployment claims data returned")
        return None


def calculate_real_rates():
    """
    PURPOSE: Demonstrates using pre-built calculation functions like get_real_rates()

    EDIT THESE: This function uses get_real_rates() as-is, but you can modify it
    to use other pre-built calculation functions from Tools.util_fred_api
    """
    logger.info("Calculating real interest rates...")
    real_rates = get_real_rates()
    real_rates.to_csv(raw_data_dir / "real_interest_rates.csv")  # EDIT: Change filename
    print(f"Real Rates shape: {real_rates.shape}")
    return real_rates


def main():
    """
    Main function demonstrating FRED data collection capabilities using gm-fred.
    """
    logger.info('Starting FRED data collection example using gm-fred')

    try:
        datasets = {}

        # Run each example function
        datasets['gdp'] = fetch_gdp_data()
        datasets['indicators'] = fetch_economic_indicators()
        datasets['real_rates'] = calculate_real_rates()
        datasets['unemployment_change'] = fetch_unemployment_change()
        datasets['treasury_monthly'] = fetch_treasury_monthly()

        # Optional table data (may fail)
        try:
            unemployment_claims = fetch_unemployment_claims_table()
            if unemployment_claims is not None:
                datasets['unemployment_claims'] = unemployment_claims
        except Exception as e:
            logger.warning(f"Could not fetch unemployment claims table: {str(e)}")

        logger.info(f"Files saved to: {raw_data_dir}")
        logger.info('FRED data collection completed successfully')
        return True

    except Exception as e:
        logger.error(f'FRED data collection failed: {str(e)}')
        raise


if __name__ == "__main__":
    main()