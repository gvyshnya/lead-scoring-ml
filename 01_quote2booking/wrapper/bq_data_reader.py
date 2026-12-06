#!/usr/bin/env python
"""This is the module to encapsulate all of the data extraction routines against 
    Google Cloud's BigQuery Datasets (databases) needed in the course of the model training,
    out-of-sample testing, and real-world prediction activities

"""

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

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

pd.options.mode.chained_assignment = None  # default='warn'

class BigQueryReader():
    def __init__(self, config):
        try:
            # print("Config:", config)
            self.config = config

            # logging level setting
            logging.basicConfig(level=self.config["logging_level"])

            script_path = os.path.dirname(os.path.abspath(__file__))
            gcp_credentials_file = os.path.join(script_path, self.config["gcp_credentials_file"])

            if not os.path.exists(gcp_credentials_file):
                misc_utils.exit_with_message(">> File or directory doesn't exist: {}. Create a new GCP credentials file: {}\nExiting..".format(
                    gcp_credentials_file, gcp_credentials_file
                ))
            
            self.credentials = service_account.Credentials.from_service_account_file(
                gcp_credentials_file, 
                scopes=["https://www.googleapis.com/auth/cloud-platform"],
            )
          
        except Exception as e:
            raise e
    
    # note: initial model training performed on the time interval below:
    # - start_date = "2018-12-31 23:59:59"
    # - end_date = "2020-11-14 23:59:59"
    def fetch_training_dataset(self, start_date: str, end_date: str) -> pd.DataFrame:
        script_path = os.path.dirname(os.path.abspath(__file__))
        query_short_name = 'training_data.sql'
        query_path = os.path.join(script_path,
            self.config["sql_query_path"], 
            query_short_name
        )
        
        jinja_templating_params = {
            'start_date': start_date,
            'end_date': end_date
        }

        with open(query_path, "r") as qf:
            query_templated = Template(qf.read().replace("\n", " "))

        query = query_templated.render(params=jinja_templating_params)

        # execute SQL on a BigQuery dataset
        return pd.read_gbq(
            query, 
            project_id=self.config["gcp_project_id"] ,
            credentials=self.credentials,
            dialect='standard',
            use_bqstorage_api=True)
    
    def fetch_exponea_email_features_for_training(self) -> pd.DataFrame:
        query_short_name = 'exponea_email_data.sql'
        script_path = os.path.dirname(os.path.abspath(__file__))
        query_path = os.path.join(
            script_path,
            self.config["sql_query_path"], 
            query_short_name
        )

        with open(query_path, "r") as qf:
            query = qf.read()

        return pd.read_gbq(
            query, 
            project_id=self.config["gcp_project_id"] ,
            credentials=self.credentials,
            dialect='standard',
            use_bqstorage_api=True)
    
    def get_exponea_data_by_customer_id(self, internal_customer_id: str) -> pd.DataFrame:
        query_short_name = 'customer_id_data.sql'
        script_path = os.path.dirname(os.path.abspath(__file__))
        query_path = os.path.join(
            script_path,
            self.config["sql_query_path"], 
            query_short_name
        )
        
        jinja_templating_params = {
            'customer_id': internal_customer_id,
        }

        with open(query_path, "r") as qf:
            query_templated = Template(qf.read().replace("\n", " "))

        query = query_templated.render(params=jinja_templating_params)

        return pd.read_gbq(
            query, 
            project_id=self.config["gcp_project_id"] ,
            credentials=self.credentials,
            dialect='standard')
    
    def get_exponea_email_data_by_customer_id(self, internal_customer_id: str) -> pd.DataFrame:
        query_short_name = 'customer_id_email_data.sql'
        script_path = os.path.dirname(os.path.abspath(__file__))
        query_path = os.path.join(
            script_path,
            self.config["sql_query_path"], 
            query_short_name
        )
        
        jinja_templating_params = {
            'customer_id': internal_customer_id,
        }

        with open(query_path, "r") as qf:
            query_templated = Template(qf.read().replace("\n", " "))

        query = query_templated.render(params=jinja_templating_params)
        return pd.read_gbq(
            query, 
            project_id=self.config["gcp_project_id"] ,
            credentials=self.credentials,
            dialect='standard')

    def get_exponea_internal_customer_id_by_cookie(self, customer_cookie: str) -> pd.DataFrame:
        query_short_name = 'get_exponea_internal_customer_id.sql'
        script_path = os.path.dirname(os.path.abspath(__file__))
        query_path = os.path.join(
            script_path,
            self.config["sql_query_path"], 
            query_short_name
        )
        
        jinja_templating_params = {
            'customer_cookie': customer_cookie,
        }

        with open(query_path, "r") as qf:
            query_templated = Template(qf.read().replace("\n", " "))

        query = query_templated.render(params=jinja_templating_params)
        df = pd.read_gbq(
            query, 
            project_id=self.config["gcp_project_id"] ,
            credentials=self.credentials,
            dialect='standard')
        
        return df['internal_customer_id'][0]


    def get_car_stats_by_model_make_trim_year(
        self, 
        car_make: str,
        car_model: str,
        car_year: int,
        car_trim: str,
        start_of_stat_interval: str
    ) -> pd.DataFrame:
        query_short_name = 'car_stat_by_make_model_trim_year.sql'
        script_path = os.path.dirname(os.path.abspath(__file__))
        query_path = os.path.join(
            script_path,
            self.config["sql_query_path"], 
            query_short_name
        )
        
        jinja_templating_params = {
            'make': car_make,
            'model': car_model,
            'year': car_year,
            'trim': car_trim,
            'start_date_of_statistics_interval': start_of_stat_interval
        }

        with open(query_path, "r") as qf:
            query_templated = Template(qf.read().replace("\n", " "))

        query = query_templated.render(params=jinja_templating_params)
        return pd.read_gbq(
            query, 
            project_id=self.config["gcp_project_id"] ,
            credentials=self.credentials,
            dialect='standard')


    def get_car_stats_by_model_make_year(
        self, 
        car_make: str,
        car_model: str,
        car_year: int,
        start_of_stat_interval: str
    ) -> pd.DataFrame:
        query_short_name = 'car_stat_by_make_model_year.sql'
        script_path = os.path.dirname(os.path.abspath(__file__))
        query_path = os.path.join(
            script_path,
            self.config["sql_query_path"], 
            query_short_name
        )
        
        jinja_templating_params = {
            'make': car_make,
            'model': car_model,
            'year': car_year,
            'start_date_of_statistics_interval': start_of_stat_interval
        }

        with open(query_path, "r") as qf:
            query_templated = Template(qf.read().replace("\n", " "))

        query = query_templated.render(params=jinja_templating_params)
        return pd.read_gbq(
            query, 
            project_id=self.config["gcp_project_id"] ,
            credentials=self.credentials,
            dialect='standard')
    
    def get_car_stats_since_date(
        self, 
        start_of_stat_interval: str
    ) -> pd.DataFrame:
        query_short_name = 'car_stats.sql'
        script_path = os.path.dirname(os.path.abspath(__file__))
        query_path = os.path.join(
            script_path,
            self.config["sql_query_path"], 
            query_short_name
        )
        
        jinja_templating_params = {
            'start_date_of_statistics_interval': start_of_stat_interval
        }

        with open(query_path, "r") as qf:
            query_templated = Template(qf.read().replace("\n", " "))

        query = query_templated.render(params=jinja_templating_params)
        return pd.read_gbq(
            query, 
            project_id=self.config["gcp_project_id"] ,
            credentials=self.credentials,
            dialect='standard')