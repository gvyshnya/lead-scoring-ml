#!/usr/bin/env python
"""This is the main entry point to the model training and testing solution.
   Its purpose is to train and evaluate all of the models pre-configured.

"""

import os
import sys
import glob
import csv
import json
import time
import datetime
import random
import argparse
import configparser
import logging

import utils.misc_utils as misc_utils
import utils.parse_config as parse_config
import train, test, train_data_reader

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["ORB, George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

""" Argument parser
"""
parser = argparse.ArgumentParser(description="Train and evaluate all models")
parser.add_argument("--config", "-c", type=str, default="config.cfg", help="Path to config file.")
parser.add_argument("--test_only", type=lambda x: (str(x).lower() == "true"), default=False, help="Skip training.")
parser.add_argument("--fetch_new_training_data", "-f", type=lambda x: (str(x).lower() == "true"), default=False, help="Fetch the latest training set data as local csv files."))
parser.add_argument("--test_set_path", "-t", type=str, default="test.csv", help="Path to an out-of-sample test set CSV file."))
args = parser.parse_args()
# Get arguments
cfg_path = args.config
test_only = args.test_only
fetch_new_training_set_data = args.fetch_new_training_data
test_set_path = args.test_set_path

""" Config parser
"""
config = configparser.ConfigParser()
# Read config file
if not os.path.exists(cfg_path):
    misc_utils.exit_with_message(">> File doesn't exist: {}\nExiting..".format(cfg_path))
else:
    print("Reading config file:", cfg_path)
    config.read(cfg_path)
# Parse config
try:
    parsed_config = parse_config.parse(config)

except Exception as e:
    logging.info("Error initializing the main application")
    logging.error(e)
    exit()

try:
    # Start a timer
    start_time = time.time()

    """ Training
    """
    if not test_only:
        if fetch_new_training_set_data:
            # initialize the data reader utility
            reader = train_data_reader.TrainingDataReader(parsed_config)

            # specify the training set data interval
            start_date = parsed_config["training_start_date"]
            end_date = parsed_config["training_end_date"]
            reader.fetch_raw_training_dataset(
                start_date=start_date, end_date=end_date
            )
            reader.fetch_exponea_email_features_for_training()
            reader.do_preprocessing()
    
        # do model training/re-training
        trainer = train.Train(parsed_config)
        trainer.train_lightgbm()

    """ Testing
    """
    tester = test.Test(parsed_config)   
    tester.test(read_from_csv=False, test_data=test_set_path)

    # Print total time taken
    elapsed_time = time.time() - start_time
    print("Total time taken:", time.strftime("%H:%M:%S", time.gmtime(elapsed_time)))
except Exception as e:
    logging.info("Error executing train and test flow")
    logging.error(e)
    exit()
