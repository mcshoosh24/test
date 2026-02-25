"""
PCE Data API Module

Downloads Personal Consumption Expenditure (PCE) price level data from BEA API.
Processes and saves the data for use in the PCE tariff pass-through analysis pipeline.
"""

import requests
import json
import logging
import pandas as pd
from .api_keys import bea_api_key

logger = logging.getLogger(__name__)


def get_bea_dir(table, dataset, frequency='M'):
    """
    Fetch data from BEA API for specified table and dataset.

    Parameters:
    -----------
    table : str
        BEA table identifier
    dataset : str
        BEA dataset name
    frequency : str, optional
        Data frequency - 'M' for monthly, 'Q' for quarterly, 'A' for annual (default: 'M')

    Returns:
    --------
    pd.DataFrame
        Normalized BEA API response data
    """
    url = f'https://apps.bea.gov/api/data/?UserID={bea_api_key}&method=GetData&DataSetName={dataset}&TableName={table}&Frequency={frequency}&Year=All&ResultFormat=JSON'
    response = requests.get(url)
    json_data = json.loads(response.text)
    
    logger.debug(f"API Response keys: {json_data.keys()}")
    if 'BEAAPI' in json_data:
        logger.debug(f"BEAAPI keys: {json_data['BEAAPI'].keys()}")
        if 'Error' in json_data['BEAAPI']:
            logger.error(f"API Error: {json_data['BEAAPI']['Error']}")
            raise Exception(f"BEA API Error: {json_data['BEAAPI']['Error']}")
        if 'Results' not in json_data['BEAAPI']:
            logger.error(f"No Results key found. Full response: {json_data}")
            raise Exception("BEA API response missing 'Results' key")
    else:
        logger.error(f"Unexpected API response: {json_data}")
        raise Exception("BEA API response missing 'BEAAPI' key")
    
    df = pd.json_normalize(json_data['BEAAPI']['Results']['Data'])
    return df

