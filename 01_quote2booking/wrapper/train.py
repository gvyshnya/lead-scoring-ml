#!/usr/bin/env python
"""
This is the module for the model training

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
__copyright__ = "Copyright 2020-2021, ABC"
__credits__ = ["George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

class Train():
    def __init__(self, config):
        try:
            # print("Config:", config)
            self.config = config
            # logging level setting
            logging.basicConfig(level=self.config["logging_level"])

        except Exception as e:
            raise e

    def train_lightgbm(self):
        try:
            if not os.path.exists(self.config["path_to_data"]):
                misc_utils.exit_with_message(">> File or directory doesn't exist: {}\nExiting..".format(
                    self.config["path_to_data"]
                ))
            
            traing_data_file = os.path.join(
                self.config["path_to_data"], 
                self.config["train_set"]) 
            
            if not os.path.exists(traing_data_file):
                misc_utils.exit_with_message(">> File or directory doesn't exist: {}\nExiting..".format(
                    traing_data_file
                ))

            logging.info("Building models for: {}".format(", ".join(self.config["model_id"])))

            model_dir = self.config["model_dir"]
            if not os.path.exists(model_dir):
                os.makedirs(model_dir)

            logging.info("Starting model training for: {}".format(", ".join(self.config["model_id"])))
            start_time = time.time()

            # reading ML-ready dataset
            data = pd.read_csv(traing_data_file)

            # impute missing values for lon and lat
            data['latitude'].fillna((data['latitude'].mean()), inplace=True)
            data['longitude'].fillna((data['longitude'].mean()), inplace=True)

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

            feature_list = [c for c in data.columns if c != self.config["target_variable"] ]
            y_train = data[self.config["target_variable"]]
            X_train = data[feature_list] 

            # the model setup
            model = lgb.LGBMClassifier(
                num_leaves=50, 
                max_depth=-1, 
                random_state=314, 
                silent=True, 
                metric='None', 
                n_jobs=4, 
                n_estimators=60,
                colsample_bytree=0.9,
                subsample=0.8,
                learning_rate=0.1
            )

            # fit the model
            model.fit(X_train, y_train)

            logging.info("Finished model training for: {}".format(", ".join(self.config["model_id"])))

            # serialize the model as a pickle
            model_pickle_path = os.path.join(
                model_dir, 
                "".join([self.config["model_id"], '.pkl'])
            )

            # remember to open the file in binary mode   
            f = open(model_pickle_path, "wb") 
            pickle.dump(model, f)
            f.close()

            # generate the MD5 hash of the modeel
            md5_hash_hex_str = load_unload.generate_md5(model_pickle_path)

            # save MD5 hash as a file
            model_md5_hash_path = os.path.join(
                model_dir, 
                "".join([self.config["model_id"], '.md5'])
            )

            f = open(model_md5_hash_path, "w")
            f.write(md5_hash_hex_str)
            f.close()

        except Exception as e:
            raise e
