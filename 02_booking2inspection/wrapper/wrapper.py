#!/usr/bin/env python
"""
This is the module with the model wrapper implementation to mimic the contract
to be implemented on the ML Backend Service end.

The wrapper operates on the contract specified below

#Input query dictionary:
{
    'make': 'alpha_numeric_string_value',
    'model': 'alpha_numeric_string_value',
    'car_age': arbitrary_float_value, 
    'mileage': arbitrary_float_value,
    'confirmed_booking': 0.0 or 1.0 flag value,
    'confirmed_booking_30min': 0.0 or 1.0 flag value,
    'invalid_email_evidence': 0.0 or 1.0 flag value,
    'surpressed_email_evidence': 0.0 or 1.0 flag value,
    'complained_email_evidence': 0.0 or 1.0 flag value,
    'reacted_email_evidence': 0.0 or 1.0 flag value,
    'cum_no_book': arbitrary_int_value, 
    'lead_price': arbitrary_float_value,
    'day_appointment_quote': arbitrary_float_value,
    'day_appointment_created': arbitrary_float_value,
    'num_of_doors': arbitrary_float_value,
    'add_model': 0/1 int flag value,
    'air_con': 0/1 int flag value,  
    'cd_player': 0/1 int flag value, 
    'gps': 0/1 int flag value, 
}

#output prediction dictionary
prediction_data = {
    'conversion_probability': proba,
    'profitability': not_implemented_placeholder,
    'expected_gross_profit': not_implemented_placeholder,
    'expected_revenue': not_implemented_placeholder,
}

The generic operation flow is anticipated to be as follows

- We get the dictionary of car lead parameters from outside the model wrapper (the respective end-user coding utility will be required)

Then the prediction data is consumed by the customers outside the ML Backend modellling servcie.

See https://abccargroup.atlassian.net/wiki/spaces/IO/pages/2074247185/Scoring+of+seller+leads+Leadscoring for more information.

"""

import os
import json
import time
import pickle
import logging

import numpy as np
from typing import Tuple

import pandas as pd
import pdpipe as pdp
import lightgbm as lgb # LightGBM Model

pd.options.mode.chained_assignment = None  # default='warn'

import utils.load_unload as load_unload
import utils.misc_utils as misc_utils
import utils.data_utils as data_utils

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"



class ModelWrapper():
    def __init__(self, config):
        try:
            # print("Config:", config)
            self.config = config

            # logging level setting
            logging.basicConfig(level=self.config["logging_level"])

            script_path = os.path.dirname(os.path.abspath(__file__))
            model_dir = os.path.join(script_path, self.config["model_dir"])

            if not os.path.exists(model_dir):
                misc_utils.exit_with_message(">> File or directory doesn't exist: {}. Create a new folder with the name {}\nExiting..".format(
                    model_dir, model_dir 
                ))
            
            model_file = os.path.join(model_dir, self.config["model_id"])
            self.model = model_file

        except Exception as e:
            logging.error("Untrappable model wrapper initialization error: {}".format(e))
            raise e
    

    def predict(self, query_dict):
        """ It will predict the conversion of a certain online customer/lead based on its cookie (as returned by Exponea)
        
        Keyword arguments:
        query_dict: Dict
        
        #Input query dictionary:
        {
            'make': 'alpha_numeric_string_value',
            'model': 'alpha_numeric_string_value',
            'car_age': arbitrary_float_value, 
            'mileage': arbitrary_float_value,
            'confirmed_booking': 0.0 or 1.0 flag value (float),
            'confirmed_booking_30min': 0.0 or 1.0 flag value (float),
            'invalid_email_evidence': 0.0 or 1.0 flag value (float),
            'surpressed_email_evidence': 0.0 or 1.0 flag value (float),
            'complained_email_evidence': 0.0 or 1.0 flag value (float),
            'reacted_email_evidence': 0.0 or 1.0 flag value (float),
            'cum_no_book': arbitrary_int_value,
            'lead_price': arbitrary_float_value,
            'day_appointment_quote': arbitrary_float_value,
            'day_appointment_created': arbitrary_float_value,
            'num_of_doors': arbitrary_float_value,
            'add_model': 'alpha_numeric_string_value',
            'air_con': 0 or 1 flag value (int), 
            'cd_player': 0 or 1 flag value (int),  
            'gps': 0 or 1 flag value (int),  
        }
        """
        not_implemented_placeholder = -999.0
        car_make = ''
        car_model = ''
        car_trim = ''
        car_year = 0
        try:

            with open(self.model, 'rb') as f:
                model = pickle.load(f)

            # prepare the feature input as a 1-row dataframe
            data = pd.DataFrame.from_dict(query_dict, orient='index').T

            # predict class label probabilities
            proba_preds = model.predict_proba(data)

            # extract the probability of the leads to convert from
            # booking (appointment) to inspection - it is the second dimension of
            # the numpy array with the predicted probabilities
            booked_proba = [proba_preds[i, 1] for i in range(proba_preds.shape[0]) ]

            profitability = not_implemented_placeholder
            expected_gross_profit = not_implemented_placeholder
            expected_revenue = not_implemented_placeholder
            
            #package the final result as a named dictionary
            prediction_data = {
                'conversion_probability': booked_proba[0],
                'profitability': profitability,
                'expected_gross_profit': expected_gross_profit,
                'expected_revenue': expected_revenue,
            }

            final_output = {
                'retail_inspection': prediction_data
            }

            return final_output

        except Exception as e:

            err_msg = "Ooops, something went wrong: {}".format(e)
            logging.debug(err_msg)
            # raise e
            prediction_data = {
                'conversion_probability': 'error',
                'profitability': 'error',
                'expected_gross_profit': 'error',
                'expected_revenue': 'error',
            }
            final_output = {
                'retail_inspection': prediction_data
            }
            return final_output