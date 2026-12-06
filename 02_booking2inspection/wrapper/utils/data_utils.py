#!/usr/bin/env python
"""Provides utilities to extract and transform data, as a part of the
prediction pipeline manipulations


"""

import hashlib
import numpy as np

import pandas as pd
import pdpipe as pdp
from typing import Dict, List, Tuple

from . import misc_utils


__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

# Pipelines/processings triggered in ML prediction time

def get_quote_to_booking_ml_pipeline(target_variable: str) -> pdp.PdPipeline:
    pipe_ml_pass1 = pdp.PdPipeline([
        pdp.ApplyByCols(
                'first_location_event_date', 
                misc_utils.location_submitted, 
                'location_submitted'
        ), # it will drop 'first_location_event_date' automatically
        pdp.ColDrop({
                    'country',
                    'booking_id',
                    'original_id',
                    'latest_id',
                    'raw_duration',
                    'end_time',
                    'session_start',
                    'cum_session_time',
                    'latest_location_event_date',
                    'appointment_id_is_blank',
                    'appointment_date',
                    'time_of_booking',
                    'time_from_quote_to_booking',
                    'consent',
                    'quote_year',
                    'model_trim_year_email',
                    'quote_email',
                    'quote_browser',
                    'quote_device',
                    'quote_day',
                    'quote_time',
                    'quote_trim'
        }),
        pdp.Encode([target_variable]),
    ])

    return pipe_ml_pass1

# Below are the data pre-proccessing-time routines

def do_raw_quote_data_transformation_pass1(quote_df: pd.DataFrame) -> pd.DataFrame:
    avg_price = lambda row: (row['quote_max_price'] + row['quote_min_price'])/2

    car_utilization = lambda row: round(row['quote_mileage'] / row['car_age'], 2)

    update_longitude = lambda row: row['location_lon'] if np.isnan(row['location_lon']) == False else row['longitude']

    update_latitude = lambda row: row['location_lat'] if np.isnan(row['location_lat']) == False else row['latitude']

    pipe_pass1 = pdp.PdPipeline([
        pdp.ColDrop({
            'locale', 'location',
            'experiment',
            'quote_utmcampaign_id', 
            'quote_utm_ad_group_id',
            'quote_utmcontent',
            'quote_offer_price',
            'quote_location',
            'utm_campaign',
        }),
        pdp.ApplyByCols([
            'latitude', 'longitude',
            'location_lon', 'location_lat',
            'location_event_count',
            'raw_duration',
            'quote_year', 
            'quote_mileage',
            'quote_min_price', 'quote_max_price', 'quote_price'
        ], pd.to_numeric),
        pdp.ApplyByCols(['quote_min_price', 
                     'quote_max_price', 
                     'quote_price',
                     'location_event_count',
                     ], misc_utils.fill_int_na), 
        pdp.ApplyToRows(avg_price, 'avg_quote_price'),
        pdp.ApplyToRows(lambda row: row['avg_quote_price'] + row['quote_price'], 'final_quote_price'),
        pdp.ApplyByCols('dataprivacyconsentaddedon', misc_utils.process_consent, 'consent'), # it will drop 'dataprivacyconsentaddedon' automatically
        pdp.ApplyByCols('booking_id', misc_utils.is_booked, 'booked', drop = False), # it will drop 'booking_id' automatically
        pdp.ApplyToRows(update_longitude, 'longitude'),
        pdp.ApplyToRows(update_latitude, 'latitude'),
        pdp.ColDrop({
            'quote_min_price', 'quote_max_price', 'quote_price', 'avg_quote_price',
            'location_lon', 'location_lat',
        }),
        pdp.ColRename({'final_quote_price': 'quote_price'}),   
        pdp.ApplyByCols([
            'quote_utmcampaign', 
            'quote_utmsource', 
            'quote_utmmedium', 
            'city',
            'state',
            'source',
        ], misc_utils.fill_categorical_na),                   
        pdp.ApplyByCols(['quote_make', 'quote_model', 'quote_utmsource', 'quote_utmmedium'], 
            misc_utils.get_canonical_string),
        pdp.ApplyByCols('quote_year', misc_utils.set_car_age_by_year, 'car_age', drop=False),
        pdp.ApplyToRows(car_utilization, 'car_utilization'),
        pdp.ApplyByCols(['quote_phone'], misc_utils.process_phone),
    ])

    df = pipe_pass1.apply(quote_df)
    return df

    
def remove_noise_in_raw_quote_data(quote_df: pd.DataFrame) -> pd.DataFrame:
    pipe_remove_noise_in_training = pdp.PdPipeline([
        pdp.DropNa(subset=['quote_year', 
        'quote_model', 'quote_trim', 'quote_mileage', 
        'quote_price', 'quote_email']),                                  
    ])

    df = pipe_remove_noise_in_training.apply(quote_df)
    return df


def clean_up_utm_sources(quote_df: pd.DataFrame) -> pd.DataFrame:
    quote_utm_sources = quote_df['quote_utmsource'].unique()
    quote_utm_sources_map = dict(zip(quote_utm_sources, quote_utm_sources))
    quote_utm_sources_map['Facebok'] = 'Facebook'

    pipe_pass2 = pdp.PdPipeline([
        pdp.MapColVals('quote_utmsource', quote_utm_sources_map),
    ]) 

    quote_df = pipe_pass2.apply(quote_df)
    return quote_df


def transform_email_features(quote_df: pd.DataFrame) -> pd.DataFrame:
    pipe_pass3 = pdp.PdPipeline([
        pdp.ColDrop({
            # 'original_id', 'latest_id',
            'internal_customer_id_x', 
            'internal_customer_id_y', 
            'lead_email'
        }),
        pdp.ApplyByCols([
            'invalid_email_evidence',
            'surpressed_email_evidence', 
            'complained_email_evidence',
            'reacted_email_evidence',
        ], misc_utils.categorize_email_feature), 
    ])

    quote_df = pipe_pass3.apply(quote_df)
    return quote_df

# This function will turn Exponea customer event collection to a data frame
# It will expect the list of dictionaries of the format below
# {
#         "properties":{
#            <dictionary of key-value pairs>
#         },
#         "timestamp":1580850810.350708,
#         "type":"<event_type_name>"
#      },
def event_list_to_df(event_list: List) -> pd.DataFrame:
    df1 = pd.DataFrame([i['properties'] for i in event_list])

    dft = pd.DataFrame([i['timestamp'] for i in event_list])

    dft = dft.rename(columns={0: 'timestamp'})

    df1['timestamp'] = dft['timestamp']

    df1['timestamp'] = pd.to_datetime(df1['timestamp'],unit='s')

    return df1