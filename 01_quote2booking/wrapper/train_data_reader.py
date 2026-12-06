#!/usr/bin/env python
"""This is the module to prepare the training set data for the model to be trained/re-trained.
The data will be fetched from Exponea-related databases in BigQuery first, and then the
pre-processing flow will be  implemented to create the modelling-ready training dataset.

"""

# reuse the logic and flow from
# - https://colab.research.google.com/drive/1pz33NV5x85-c3DmQ_SqLib1rH3XCmY-N
# - https://colab.research.google.com/drive/1AN59KzH3iQgsGTkpQwrstvWO2_Vwxnq4

import os
import json
import time
import pickle
import logging

import numpy as np

import pandas as pd

from jinja2 import Template
from google.oauth2 import service_account

# Import model-specific packages
import utils.misc_utils as misc_utils
from bq_data_reader import BigQueryReader
from preprocessing import Preprocessor

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

pd.options.mode.chained_assignment = None  # default='warn'

class TrainingDataReader():
    def __init__(self, config):
        try:
            # print("Config:", config)
            self.config = config

            # logging level setting
            logging.basicConfig(level=self.config["logging_level"])

            if not os.path.exists(self.config["gcp_credentials_file"]):
                misc_utils.exit_with_message(">> File or directory doesn't exist: {}. Create a new GCP credentials file: {}\nExiting..".format(
                    self.config["gcp_credentials_file"], self.config["gcp_credentials_file"] 
                ))

        except Exception as e:
            raise e
    
    # note: initial model training performed on the time interval below:
    # - start_date = "2018-12-31 23:59:59"
    # - end_date = "2020-11-14 23:59:59"
    def fetch_raw_training_dataset(self, start_date: str, end_date: str):
        bq_reader = BigQueryReader(self.config)
        logging.debug("TrainingDataReader >> fetch_training_dataset: started fetching the raw training data...")
        data_df = bq_reader.fetch_training_dataset(start_date, end_date)
        logging.debug("TrainingDataReader >> fetch_training_dataset: saving the data as a csv file...")
        output_csv_path = os.path.join(
            self.config["path_to_data"],
            self.config["train_set"]
        )
        data_df.to_csv(output_csv_path, index=False)
        logging.info("".join["Raw training data fetched successfully: ", output_csv_path])
    
    def fetch_exponea_email_features_for_training(self):
        bq_reader = BigQueryReader(self.config)
        logging.debug("TrainingDataReader >> fetch_exponea_email_features_for_training: started fetching the raw email feature data...")
        data_df = bq_reader.fetch_exponea_email_features_for_training()
        logging.debug("TrainingDataReader >> fetch_exponea_email_features_for_training: saving the data as a csv file...")
        output_csv_path = os.path.join(
            self.config["path_to_data"],
            self.config["exponea_email_data"]
        )
        data_df.to_csv(output_csv_path, index=False)
        logging.info("".join["Raw email feature data fetched successfully: ", output_csv_path])

    def do_preprocessing(self):

        pr = Preprocessor(self.config)

        # read raw CSV data with features from the storage space
        quote_features_csv_path = os.path.join(
            self.config["path_to_data"],
            self.config["train_set"]
        )

        raw_quotes_data = pd.read_csv(quote_features_csv_path)

        email_features_csv_path = os.path.join(
            self.config["path_to_data"],
            self.config["exponea_email_data"]
        )

        raw_email_data = pd.read_csv(email_features_csv_path)

        data_df = pr.process_data( 
            raw_quote_data=raw_quotes_data,
            email_features_data=raw_email_data,
            is_for_training=True
        )

        data_df = pr.do_undersampling(data_df)

        # save the final training set ready to use in ML
        output_csv_path = os.path.join(
            self.config["path_to_data"],
            self.config["quote_to_booking_data"]
        )
        data_df.to_csv(output_csv_path, index=False)
        logging.info("".join["The final training set data created and saved successfully: ", output_csv_path])