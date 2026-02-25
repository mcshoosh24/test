import pandas as pd
import fredpy as fp
import time
import requests

from .api_keys import fred_api_key


def gm_test(data:list)-> pd.DataFrame:
    return pd.DataFrame({'col': data})

def get_fred_series(series:str, 
                    series_name:str, 
                    change:int= 0, 
                    convert:tuple[str, str]= ('', ''), 
                    index_dates=False) -> pd.DataFrame:
    """_summary_
    Args:
        series (str): _description_
        series_name (str): _description_
        change (int, optional): _description_. Defaults to None.
        convert (tuple[str, str], optional): [0] is freq and [1] is agg type. Defaults to ('', '').
                    freq (string):      Abbreviation of desired frequency: 'D','W','M','Q','A'
                    method (string):    How to resample the data: 'first', 'last', 'mean' (default), 'median',
                                    'min', 'max', 'sum'
        index_dates (bool): True sends date column to index
    """
    if ' ' in series_name:
        print("No spaces in series name please!")
    fp.api_key= fred_api_key
    fred_series = fp.series(series)
    if convert is not ('', ''):
        fred_series= fred_series.as_frequency(convert[0], convert[1])
    fred_series= pd.DataFrame(fred_series.data).reset_index()
    fred_series.rename({'value': series_name}, axis=1, inplace=True)
    fred_series['date']= pd.to_datetime(fred_series['date'])
    # rate of change calculate
    if change != 0:
        fred_series[series_name]= fred_series[series_name].pct_change(change)
    if index_dates == True:
        fred_series= fred_series.set_index('date')
    return(fred_series)


def get_real_rates():
    fed_funds= get_fred_series('FEDFUNDS', 'fed_funds')
    fed_funds['fed_funds']= fed_funds['fed_funds'] / 100

    cpi= get_fred_series('CPIAUCSL', 'cpi_yoy', change=12)

    real_rates= pd.merge(
        left=fed_funds,
        left_on= 'date',
        right= cpi,
        right_on='date'
    )

    real_rates['real_rates']= real_rates['fed_funds'] - real_rates['cpi_yoy']
    real_rates= real_rates.set_index('date')
    return real_rates

def get_series_in_table(release_id, element_id) -> dict:
    """_summary_ 
    weekly unemployment claims example:
    https://fred.stlouisfed.org/release/tables?rid=180&eid=258888
    release id == 180
    element id == 258888

    Args:
        release_id (str): _description_ 
        element_id (str): _description_

    Returns:
        pd.DataFrame: _description_
    """
    url= f'https://api.stlouisfed.org/fred/release/tables?release_id={release_id}&api_key={fred_api_key}&element_id={element_id}&file_type=json'
    resp = requests.get(url=url)
    if resp.status_code == 200:
        return resp.json()
    else:
        raise requests.HTTPError(f"FRED API request failed: {resp.status_code} {resp.text}")


def get_all_series_in_release(release_id):
    url= f'https://api.stlouisfed.org/fred/release/series?release_id={release_id}&api_key={fred_api_key}&file_type=json'
    resp = requests.get(url=url)
    if resp.status_code == 200:
        return resp.json()
    else:
        raise requests.HTTPError(f"FRED API request failed: {resp.status_code} {resp.text}")


def get_multiple_series(series_dict:dict):
    """_summary_

    Args:
        series_dict (dict): key:name
    """
    data_list= []
    len_series= len(series_dict)
    for i, (key, name) in enumerate(series_dict.items()):
        print(key, name, i+1, len_series)
        time.sleep(1)
        data_list.append(get_fred_series(
            series= key,
            series_name= name.replace(" ", "_"),
            index_dates=True))

    return pd.concat(data_list, axis=1)

def get_data_from_table(release_id, element_id) -> pd.DataFrame:
    """returns pandas df of table's values given release and element ids

    Args:
        release_id (_type_): _description_
        element_id (_type_): _description_

    Returns:
        pd.DataFrame: _description_
    """
    table_meta_data= get_series_in_table(release_id=release_id, element_id=element_id)
    series_ids= [table_meta_data['elements'][c]['series_id'] for c in table_meta_data['elements']]
    names= [table_meta_data['elements'][c]['name'] for c in table_meta_data['elements']]
    temp_dict= {}
    for id, name in zip(series_ids, names):
        temp_dict[id]= name
    temp= get_multiple_series(temp_dict)
    return temp
