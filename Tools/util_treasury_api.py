"""
Treasury Fiscal Data API Module

Downloads federal financial data from the U.S. Treasury Fiscal Data API.
Based on Representational State Transfer (RESTful API) that accepts GET requests
and returns JSON responses.

API Documentation: https://fiscaldata.treasury.gov/api-documentation/
"""

import pandas as pd
from typing import Optional, List, Dict
from .util_census_api import CachedAPIClient
from .path_management import data_dir


class TreasuryAPIClient(CachedAPIClient):
    """
    Treasury Fiscal Data API client with automatic caching.

    Inherits from CachedAPIClient to provide automatic response caching,
    rate limiting, and data persistence.
    """

    BASE_URL = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service"

    def __init__(self, cache_hours: int = 24):
        """
        Initialize Treasury API client.

        Args:
            cache_hours: How many hours to keep cached data fresh (default: 24)
        """
        super().__init__(
            cache_name="treasury_fiscal",
            cache_dir=data_dir / "cache",
            cache_hours=cache_hours
        )
        # Treasury API is open and doesn't require authentication
        self.logger.info("Treasury Fiscal Data API client initialized")

    def get_fiscal_data(
        self,
        endpoint: str,
        fields: Optional[List[str]] = None,
        filters: Optional[Dict[str, str]] = None,
        sort: Optional[List[str]] = None,
        page_size: int = 10000,
        page_number: int = 1,
        response_format: str = "json"
    ) -> pd.DataFrame:
        """
        Fetch data from Treasury Fiscal Data API endpoint.

        Args:
            endpoint: API endpoint path (e.g., 'v2/accounting/od/debt_to_penny')
            fields: List of field names to return (default: all fields)
            filters: Dictionary of filters to apply
                     Format: {'field_name': 'operator:value'}
                     Operators: 'eq', 'lt', 'lte', 'gt', 'gte', 'in'
                     Example: {'record_date': 'gte:2020-01-01'}
            sort: List of fields to sort by (prefix with '-' for descending)
                  Example: ['-record_date', 'country_currency_desc']
            page_size: Number of records per page (default: 10000, max: 10000)
            page_number: Page number to retrieve (default: 1)
            response_format: Response format - 'json', 'csv', or 'xml' (default: 'json')

        Returns:
            pd.DataFrame: Data from the API endpoint

        Example:
            >>> client = TreasuryAPIClient()
            >>> # Get debt data from 2020 onwards
            >>> df = client.get_fiscal_data(
            ...     endpoint='v2/accounting/od/debt_to_penny',
            ...     fields=['record_date', 'debt_held_public_amt', 'tot_pub_debt_out_amt'],
            ...     filters={'record_date': 'gte:2020-01-01'},
            ...     sort=['-record_date']
            ... )
        """
        # Build URL with parameters
        url = self._build_url(
            endpoint=endpoint,
            fields=fields,
            filters=filters,
            sort=sort,
            page_size=page_size,
            page_number=page_number,
            response_format=response_format
        )

        # Use parent class's cached get_data method
        return self.get_data(url)

    def get_all_pages(
        self,
        endpoint: str,
        fields: Optional[List[str]] = None,
        filters: Optional[Dict[str, str]] = None,
        sort: Optional[List[str]] = None,
        page_size: int = 10000,
        max_pages: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Fetch all pages of data from a Treasury API endpoint.

        Automatically handles pagination to retrieve complete datasets.

        Args:
            endpoint: API endpoint path
            fields: List of field names to return
            filters: Dictionary of filters to apply
            sort: List of fields to sort by
            page_size: Number of records per page (default: 10000)
            max_pages: Maximum number of pages to fetch (default: all)

        Returns:
            pd.DataFrame: Combined data from all pages
        """
        all_data = []
        page_number = 1

        while True:
            if max_pages and page_number > max_pages:
                self.logger.info(f"Reached maximum pages limit: {max_pages}")
                break

            self.logger.info(f"Fetching page {page_number}...")

            df = self.get_fiscal_data(
                endpoint=endpoint,
                fields=fields,
                filters=filters,
                sort=sort,
                page_size=page_size,
                page_number=page_number
            )

            if df.empty:
                self.logger.info("No more data to fetch")
                break

            all_data.append(df)

            # Check if there are more pages
            if len(df) < page_size:
                self.logger.info(f"Retrieved all data ({page_number} pages)")
                break

            page_number += 1

        if not all_data:
            return pd.DataFrame()

        combined_df = pd.concat(all_data, ignore_index=True)
        self.logger.info(f"Total records retrieved: {len(combined_df)}")
        return combined_df

    def _build_url(
        self,
        endpoint: str,
        fields: Optional[List[str]] = None,
        filters: Optional[Dict[str, str]] = None,
        sort: Optional[List[str]] = None,
        page_size: int = 10000,
        page_number: int = 1,
        response_format: str = "json"
    ) -> str:
        """
        Build complete API URL with parameters.

        Args:
            endpoint: API endpoint path
            fields: List of field names
            filters: Dictionary of filters
            sort: List of sort fields
            page_size: Records per page
            page_number: Page number
            response_format: Response format

        Returns:
            str: Complete API URL
        """
        # Start with base URL and endpoint
        url = f"{self.BASE_URL}/{endpoint.lstrip('/')}"

        # Build query parameters
        params = []

        # Add fields parameter
        if fields:
            params.append(f"fields={','.join(fields)}")

        # Add filter parameter
        if filters:
            filter_strings = [f"{field}:{value}" for field, value in filters.items()]
            params.append(f"filter={','.join(filter_strings)}")

        # Add sort parameter
        if sort:
            params.append(f"sort={','.join(sort)}")

        # Add format parameter
        if response_format != "json":
            params.append(f"format={response_format}")

        # Add pagination parameters
        params.append(f"page[size]={page_size}")
        params.append(f"page[number]={page_number}")

        # Combine all parameters
        if params:
            url += "?" + "&".join(params)

        return url

    def _clean_dataframe(self, data: Dict) -> pd.DataFrame:
        """
        Convert Treasury API JSON response to pandas DataFrame.

        Treasury API returns data in format:
        {
            "data": [...],
            "meta": {...},
            "links": {...}
        }

        Args:
            data: JSON response from Treasury API

        Returns:
            pd.DataFrame: Cleaned DataFrame
        """
        if not data or 'data' not in data:
            self.logger.warning("API returned empty or invalid data")
            return pd.DataFrame()

        # Extract data array
        data_array = data['data']

        if not data_array:
            self.logger.warning("API returned no data records")
            return pd.DataFrame()

        # Convert to DataFrame
        df = pd.DataFrame(data_array)

        # Log metadata if available
        if 'meta' in data:
            meta = data['meta']
            total_count = meta.get('total-count', 'unknown')
            self.logger.info(f"Retrieved {len(df)} of {total_count} total records")

        self.logger.info(f"Created DataFrame: {len(df)} rows × {len(df.columns)} columns")
        return df


def get_treasury_data(
    endpoint: str,
    fields: Optional[List[str]] = None,
    filters: Optional[Dict[str, str]] = None,
    sort: Optional[List[str]] = None,
    page_size: int = 10000,
    fetch_all: bool = False,
    max_pages: Optional[int] = None,
    cache_hours: int = 24
) -> pd.DataFrame:
    """
    Simple interface to fetch Treasury Fiscal Data API data.

    This is a convenience function that creates a TreasuryAPIClient instance
    and fetches data. Use this for one-off queries. For multiple queries,
    create a TreasuryAPIClient instance to reuse the cache connection.

    Args:
        endpoint: API endpoint path (e.g., 'v2/accounting/od/debt_to_penny')
        fields: List of field names to return (default: all fields)
        filters: Dictionary of filters to apply
                 Format: {'field_name': 'operator:value'}
                 Example: {'record_date': 'gte:2020-01-01'}
        sort: List of fields to sort by (prefix with '-' for descending)
        page_size: Number of records per page (default: 10000)
        fetch_all: If True, fetch all pages of data (default: False)
        max_pages: Maximum pages to fetch when fetch_all=True (default: all)
        cache_hours: How many hours to keep cached data fresh (default: 24)
                     Set to 0 to always fetch fresh data

    Returns:
        pd.DataFrame: Data from the API endpoint

    Example:
        >>> # Get recent debt data with default 24-hour cache
        >>> df = get_treasury_data(
        ...     endpoint='v2/accounting/od/debt_to_penny',
        ...     fields=['record_date', 'tot_pub_debt_out_amt'],
        ...     filters={'record_date': 'gte:2024-01-01'},
        ...     sort=['-record_date']
        ... )

        >>> # Get all exchange rates with 1-week cache (historical data doesn't change)
        >>> df = get_treasury_data(
        ...     endpoint='v1/accounting/od/rates_of_exchange',
        ...     fields=['country_currency_desc', 'exchange_rate', 'record_date'],
        ...     filters={
        ...         'country_currency_desc': 'in:(Canada-Dollar,Mexico-Peso)',
        ...         'record_date': 'gte:2020-01-01'
        ...     },
        ...     fetch_all=True,
        ...     cache_hours=168  # 1 week
        ... )

        >>> # Force fresh data (bypass cache)
        >>> df = get_treasury_data(
        ...     endpoint='v1/accounting/dts/operating_cash_balance',
        ...     cache_hours=0  # No cache, always fetch fresh
        ... )
    """
    client = TreasuryAPIClient(cache_hours=cache_hours)

    if fetch_all:
        return client.get_all_pages(
            endpoint=endpoint,
            fields=fields,
            filters=filters,
            sort=sort,
            page_size=page_size,
            max_pages=max_pages
        )
    else:
        return client.get_fiscal_data(
            endpoint=endpoint,
            fields=fields,
            filters=filters,
            sort=sort,
            page_size=page_size
        )


# Commonly used endpoints for convenience
COMMON_ENDPOINTS = {
    # Debt Data
    'debt_to_penny': 'v2/accounting/od/debt_to_penny',
    'debt_outstanding': 'v1/debt/mspd/mspd_table_1',
    'interest_rates': 'v2/accounting/od/avg_interest_rates',

    # Treasury Statements
    'monthly_treasury_statement': 'v1/accounting/mts/mts_table_5',
    'daily_treasury_statement': 'v1/accounting/dts/operating_cash_balance',

    # Exchange Rates
    'exchange_rates': 'v1/accounting/od/rates_of_exchange',

    # Revenue and Spending
    'federal_revenue': 'v1/accounting/mts/mts_table_4',
    'federal_spending': 'v1/accounting/mts/mts_table_3',
}


def get_debt_to_penny(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    fetch_all: bool = False
) -> pd.DataFrame:
    """
    Get daily debt outstanding data (Debt to the Penny).

    Args:
        start_date: Start date in 'YYYY-MM-DD' format (default: all)
        end_date: End date in 'YYYY-MM-DD' format (default: all)
        fetch_all: Fetch all pages if dataset is large (default: False)

    Returns:
        pd.DataFrame: Daily debt data
    """
    filters = {}
    if start_date:
        filters['record_date'] = f'gte:{start_date}'
    if end_date:
        # Add end date filter if start_date already exists
        if 'record_date' in filters:
            # Need to make separate call or combine logically
            filters['record_date'] = filters['record_date']
            # Treasury API doesn't support multiple filters on same field easily
            # So we'll filter after fetching
            df = get_treasury_data(
                endpoint=COMMON_ENDPOINTS['debt_to_penny'],
                filters=filters,
                sort=['-record_date'],
                fetch_all=fetch_all
            )
            df['record_date'] = pd.to_datetime(df['record_date'])
            return df[df['record_date'] <= end_date]
        else:
            filters['record_date'] = f'lte:{end_date}'

    return get_treasury_data(
        endpoint=COMMON_ENDPOINTS['debt_to_penny'],
        filters=filters if filters else None,
        sort=['-record_date'],
        fetch_all=fetch_all
    )


def get_exchange_rates(
    countries: Optional[List[str]] = None,
    start_date: Optional[str] = None,
    fetch_all: bool = True
) -> pd.DataFrame:
    """
    Get Treasury Reporting Rates of Exchange.

    Args:
        countries: List of country-currency descriptions
                   Example: ['Canada-Dollar', 'Mexico-Peso']
        start_date: Start date in 'YYYY-MM-DD' format
        fetch_all: Fetch all pages (default: True)

    Returns:
        pd.DataFrame: Exchange rate data
    """
    filters = {}

    if countries:
        # Format for 'in' operator
        countries_str = ','.join(countries)
        filters['country_currency_desc'] = f'in:({countries_str})'

    if start_date:
        filters['record_date'] = f'gte:{start_date}'

    return get_treasury_data(
        endpoint=COMMON_ENDPOINTS['exchange_rates'],
        fields=['country_currency_desc', 'exchange_rate', 'record_date'],
        filters=filters if filters else None,
        fetch_all=fetch_all
    )
