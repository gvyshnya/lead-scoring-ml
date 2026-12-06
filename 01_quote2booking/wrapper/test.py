#!/usr/bin/env python
"""This is the module for the model testing

   Initial implementation inherited from one created by Saikit Basak (saikat.basak@abc.com)
   on Mar 26, 2020

"""

import os
import json
import time
import pickle
import logging

import numpy as np

import pandas as pd
import pdpipe as pdp
import lightgbm as lgb # LightGBM Model

pd.options.mode.chained_assignment = None  # default='warn'

# Import model-specific packages


import utils.load_unload as load_unload
import utils.misc_utils as misc_utils
import utils.data_utils as data_utils

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["ORB, George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

class Test():
    def __init__(self, config, model_file = None):
        try:
            # print("Config:", config)
            self.config = config

            # logging level setting
            logging.basicConfig(level=self.config["logging_level"])

            if not os.path.exists(self.config["model_dir"]):
                misc_utils.exit_with_message(">> File or directory doesn't exist: {}. Create a new folder with the name {}\nExiting..".format(
                    self.config["model_dir"], self.config["model_dir"] 
                ))
            
            self.model = model_file
        except Exception as e:
            raise e

    # test_data is expected to be a dataframe of a path to a csv file without the target variable
    def test(self, read_from_csv: bool, test_data: pd.DataFrame):
        try:
            if read_from_csv == False:
                if isinstance(test_data, pd.DataFrame):
                    data = test_data
                else:
                    misc_utils.exit_with_message('>> Input is not a valid dataframe')
            else:
                data = pd.read_csv(test_data)
        except:
            print('>> Ensure the input is either a CSV file or a valid dataframe')
            
        model = self.model
        
        # impute missing values for lon and lat
        data['latitude'].fillna((data['latitude'].mean()), inplace=True)
        data['longitude'].fillna((data['longitude'].mean()), inplace=True)

        latest_customer_ids = data['latest_id']

        # Model-specific feature engineering, Pass 1
        # - drop columns that do not add value in the Quotes-to-Booking forecasting
        # - encode cat variables

        pipe_ml_pass1 = data_utils.get_quote_to_booking_ml_pipeline(
            self.config["target_variable"]
        )
        data = pipe_ml_pass1.apply(data)

        # detect categorical variables, put to the list
        cat_var = data.columns[data.dtypes == 'object'].to_list()

        # cast categorical values to pd categorical  type - 
        # that's is the input requirement of LightGBM as for the cat predictors
        data[cat_var] = data[cat_var].astype('category')

        # set the random number generator to a consistent state
        np.random.seed(1)

        # predict class label on the out-of-sample data
        preds = model.predict(data)
 
        # predict class label probabilities
        proba_preds = model.predict_proba(data)

        # extract the probability of the leads to convert from
        # quote to booking (appointment) - it is the second dimension of
        # the numpy array with the predicted probabilities
        booked_proba = [proba_preds[i, 1] for i in range(proba_preds.shape[0]) ]

        #package the final result as a dataframe
        frame = { 'customer_id': latest_customer_ids, 'booked_proba': booked_proba } 
  
        result_df = pd.DataFrame(frame)

        return result_df
