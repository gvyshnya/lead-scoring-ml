#!/usr/bin/env python
"""
This is the module to implement the data preprocessing needed for
quote-to-booking model flow

Its functionality will be used in two scenarios
- preprocessing the raw training data extracted during the model re-training and preparation of the new training data files
- preproccessing the out-of-sample data extracted from Exponea (per each customer_id) 
  during the actual lead scoring in the production mode


"""

import os
import json
import time
import pickle
import logging

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple

pd.options.mode.chained_assignment = None  # default='warn'

# Import model-specific packages

from utils.parse_config import OosDataExtractionMethod as oosdem

import utils.load_unload as load_unload
import utils.misc_utils as misc_utils
import utils.data_utils as data_utils

__author__ = "George Vyshnya, Haseeb Warsi"
__copyright__ = "Copyright reducted"
__credits__ = ["George Vyshnya, Haseeb Warsi"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

class Preprocessor():
    def __init__(self, config):
        try:
            # print("Config:", config)
            self.config = config

            # logging level setting
            logging.basicConfig(level=self.config["logging_level"])

        except Exception as e:
            logging.error("Untrappable model wrapper initialization error: {}".format(e))
            raise e
    
    # it leverages the master data reader/preprocessing logic as implemented originally in
    # https://colab.research.google.com/drive/1pz33NV5x85-c3DmQ_SqLib1rH3XCmY-N
    def process_data(self, 
        raw_quote_data: pd.DataFrame,
        email_features_data: pd.DataFrame,
        is_for_training: bool = True) -> pd.DataFrame:

        # find indices that have the smallest time difference between the quote time and the 
        # booking time
        min_indices = raw_quote_data.groupby('booking_id')['time_from_quote_to_booking'].idxmin()

        raw_quote_data.loc[~raw_quote_data.index.isin(min_indices), 'booking_id':] = np.NaN

        if is_for_training:
            raw_quote_data = data_utils.remove_noise_in_raw_quote_data(raw_quote_data)

        raw_quote_data = data_utils.do_raw_quote_data_transformation_pass1(raw_quote_data)

        raw_quote_data = data_utils.clean_up_utm_sources(raw_quote_data)

        # join email features 
        raw_quote_data = pd.merge(raw_quote_data, email_features_data, how='left', 
            left_on=['latest_id', 'quote_email'], right_on=['internal_customer_id',	'lead_email']
        )

        # transform email features into categorical format
        raw_quote_data = data_utils.transform_email_features(raw_quote_data)

        # create the surrogate lead id used to group number of quotes
        raw_quote_data['model_trim_year_email'] = raw_quote_data['quote_model'] + '_' + raw_quote_data['quote_trim']+ '_'+ raw_quote_data['quote_year'].astype(int).astype(str) + '_' + raw_quote_data['quote_email']

        # create a binary variable for cum sum to get number of cumulative quotes
        raw_quote_data['appointment_id_is_blank'] = np.where(
            raw_quote_data['booked'] == 'Not booked', 1, 0
        ) 

        # sort dataframe by lead id and time
        raw_quote_data = raw_quote_data.sort_values(
            ['model_trim_year_email', 'quote_time', 'time_of_booking']
        )

        # get cumulative number of quotes for a lead id
        raw_quote_data['cum_no_quote'] = raw_quote_data.groupby(
            [raw_quote_data.model_trim_year_email, 
            (raw_quote_data.groupby('model_trim_year_email').appointment_id_is_blank.diff() != 0).cumsum()]
            )['appointment_id_is_blank'].cumsum()
        logging.debug('Preprocessing > calculated cumulative number of quotes for a lead id')

        # replace 0 with nan, 0 shows up at last quote due to the groupby
        raw_quote_data['cum_no_quote'] = raw_quote_data['cum_no_quote'].replace(0, np.NaN)
        logging.debug('Preprocessing > did 0-to-NaN replacement in cum_no_quote')

        # use forward fill to fill the last quote that resulted in a booking with 
        # the second last value from the cumsum, fill remaining nas with 0
        raw_quote_data['cum_no_quote'] = raw_quote_data.groupby(
            ['model_trim_year_email'])['cum_no_quote'].fillna(method ='ffill').fillna(0)
        logging.debug('Preprocessing > did the forward filling of NaN in cum_no_quote')

        # add one to the final quote that resulted in a booking
        raw_quote_data['cum_no_quote'] = np.where(
            raw_quote_data['booked'] == 'Not booked', 
            raw_quote_data['cum_no_quote'], 
            raw_quote_data['cum_no_quote'] + 1)  
        logging.debug('Preprocessing > incremented prev quote number for the final quote that resulted in a booking')

        # add cumulative session time
        raw_quote_data['cum_session_time'] = raw_quote_data.groupby(
            [raw_quote_data.model_trim_year_email, 
            (raw_quote_data.groupby('model_trim_year_email').appointment_id_is_blank.diff() != 0).cumsum()]
        )['raw_duration'].cumsum()

        raw_quote_data['cum_session_time'] = np.where(
            (pd.notna(raw_quote_data['booking_id']) & raw_quote_data['cum_no_quote'] > 1), 
            np.NaN, raw_quote_data['cum_session_time'])

        raw_quote_data['cum_session_time'] = raw_quote_data.groupby(
            ['model_trim_year_email'])['cum_session_time'].fillna(method ='ffill')
        
        raw_quote_data['cum_session_time'] = np.where(
            (pd.notna(raw_quote_data['booking_id']) & raw_quote_data['cum_no_quote'] > 1), 
            raw_quote_data['cum_session_time'] + raw_quote_data['raw_duration'], 
            raw_quote_data['cum_session_time'])
        logging.debug('Preprocessing > added cum_session_time')

        # get diff between each quote, NA means it was first quote
        raw_quote_data['quote_time_diff'] = raw_quote_data.groupby('model_trim_year_email').quote_time.diff() / pd.Timedelta(hours=1)
        logging.debug('Preprocessing > added quote_time_diff')

        raw_quote_data['avg_quote_time_diff'] = raw_quote_data.groupby('model_trim_year_email')['quote_time_diff'].transform('mean')
        logging.debug('Preprocessing > added avg_quote_time_diff')

        raw_quote_data['max_quote_time_diff'] = raw_quote_data.groupby('model_trim_year_email')['quote_time_diff'].transform('max')
        logging.debug('Preprocessing > added max_quote_time_diff')

        raw_quote_data[['quote_time_diff', 'avg_quote_time_diff', 'max_quote_time_diff']] = raw_quote_data[['quote_time_diff', 'avg_quote_time_diff', 'max_quote_time_diff']].fillna(0) 
        logging.debug('Preprocessing > filled NaNs in max_quote_time_diff, avg_quote_time_diff, and quote_time_diff')
        
        raw_quote_data['num_of_unique_cars_quoted'] = raw_quote_data.groupby('original_id')['model_trim_year_email'].transform('nunique') 
        logging.debug('Preprocessing > added num_of_unique_cars_quoted')
        logging.debug('Preprocessing > finished successfully')

        # note: the target variable ('booked') created as a part of the pipeline
        # you will have to drop it from raw_quote_data in the outer code loop/level, if operating
        # in out-of-sample prediction mode
        return raw_quote_data


    def do_undersampling(raw_quote_data: pd.DataFrame) -> pd.DataFrame:
        logging.debug('Preprocessing > do_undersampling: started')
        # prepare the undersampled dataset, balanced on 'booked' class labels, ready for ML classification experiments
        booked_yes =  raw_quote_data[raw_quote_data['booked'] == 'Booked']
        booked_quotes_count = booked_yes.shape[0]

        # collate the surrogate lead index list 
        booked_lead_list = booked_yes['model_trim_year_email'].unique()

        # subset non-booked quotes rows
        booked_no =  raw_quote_data[raw_quote_data['booked'] == 'Not booked']

        # further subset booked_no by leads not observed in booked subset
        booked_no = booked_no[~booked_no.model_trim_year_email.isin(booked_lead_list)]

        # try mapping
        agg_no_booking = booked_no.groupby(['model_trim_year_email'], as_index=False).agg({'cum_no_quote': 'max'})
        agg_no_booking['last_quote_by_lead'] = 1 # we will use this flag col to filter the records after we join agg data into booked_no

        # join last quote flag into booked_no

        booked_no = pd.merge(booked_no, agg_no_booking, how='left', 
            left_on=['model_trim_year_email',	'cum_no_quote'], 
            right_on=['model_trim_year_email',	'cum_no_quote']
        )

        # subset booked_no by the latest quotes per a lead only
        booked_no =  booked_no[booked_no['last_quote_by_lead'] == 1]
        # now drop 'last_quote_by_lead' as it is no more needed
        booked_no = booked_no.drop(['last_quote_by_lead'], axis=1)

        # finally, further select only the booked_quotes_count of records from booked_no
        # in a randomized fashion
        # it will create a balanced set on booked vs. not booked quotes at the end
        booked_no = booked_no.sample(n=booked_quotes_count)

        # concatenate booked_yes and booked_no into an ML-ready undersampled dataset with balanced ratio of 'booked' class labels
        ml_ready_df = pd.concat([booked_yes, booked_no])
        logging.debug('Preprocessing > do_undersampling: started')

        return ml_ready_df

