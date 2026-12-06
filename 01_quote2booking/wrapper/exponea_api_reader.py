#!/usr/bin/env python
"""This is the module to encapsulate of the operations with Exponea Web API

Note: you can check the complete reference to Exponea Web REST API in https://docs.exponea.com/reference
​
"""
import os
import json
import requests
import base64
import logging
import configparser
import pandas as pd
import numpy as np

from exponea_customer import ExponeaCustomer

import utils.misc_utils as misc_utils
import utils.data_utils as data_utils
import utils.parse_config as parse_config


__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

class ExponeaAPIReader():
    def __init__(self, config):
        try:
            # print("Config:", config)
            self.config = config

            # logging level setting
            logging.basicConfig(level=self.config["logging_level"])

            # set basic settings of Exponea Web API and the script environment

            script_path = os.path.dirname(os.path.abspath(__file__))

            self.project_token = self.config["exponea_project_token"]
            self.api_base_url = self.config["exponea_api_endpoint_url"]

            exponea_user_name = self.config["exponea_api_user_name"] 
            exponea_user_pass = self.config["exponea_api_user_password"]

            # generate the base64-encoded hash as per the requirements of Exponea Web API access,
            # to use for authentication purpose on each of the upcoming Web API requests
            basic_access_token = "{}:{}".format(exponea_user_name, exponea_user_pass)
            encoded_token = base64.b64encode(str.encode(basic_access_token))
            generated_hash = encoded_token.decode()

            self.user_b64_hash_code = generated_hash
            
          
        except Exception as e:
            raise e

    # see the specification of the respective Expone Web REST API per
    # https://docs.exponea.com/reference#customer-attributes
    def exponea_get_customer_data(self, customer_id: str):
        payload = {
            "customer_ids": {"cookie": customer_id},
            "attributes": [
                {
                    "type": "property",
                    "property": "status"
                },
                {
                    "type": "property",
                    "property": "contactId"
                },
                {
                    "type": "property",
                    "property": "make"
                },
                {
                    "type": "property",
                    "property": "model"
                },
                {
                    "type": "property",
                    "property": "trim"
                },
                {
                    "type": "property",
                    "property": "year"
                },
                {
                    "type": "property",
                    "property": "mileage"
                },
                {
                    "type": "property",
                    "property": "phone"
                },
                {
                    "type": "property",
                    "property": "email"
                },
                {
                    "type": "property",
                    "property": "quote_PriceMin"
                },
                {
                    "type": "property",
                    "property": "quote_PriceMax"
                },
                {
                    "type": "property",
                    "property": "quote_Price"
                },
                {
                    "type": "property",
                    "property": "utmCampaign"
                },
                {
                    "type": "property",
                    "property": "utmSource"
                },
                {
                    "type": "property",
                    "property": "utmMedium"
                },
                {
                    "type": "property",
                    "property": "utmContent"
                },
                {
                    "type": "property",
                    "property": "utmCampaignId"
                },
                {
                    "type": "property",
                    "property": "utmAdgroupId"
                },
            ]
        }

        api_url = "{}/data/v2/projects/{}/customers/attributes####".format(
            self.api_base_url,
            self.project_token
        )

        # "Authorization": "Basic/Token <basic auth token/public token>",
        headers = {
            "Authorization": "".join(["Basic ", self.user_b64_hash_code]),
            "Content-type": "application/json"
        }

        response = requests.request("POST", api_url, json=payload, headers=headers)

        res = response.json()
        if res['success']:
            # preparare the well-formed output as a dictionary with customer attributes
            customer_details = {}
            customer_info = res['results']
            customer_info[0]['value']
            customer_details['booking_status'] = customer_info[0]['value']
            customer_details['customer_id'] = customer_info[1]['value']
            customer_details['make'] = customer_info[2]['value']
            customer_details['model'] = customer_info[3]['value']
            customer_details['trim'] = customer_info[4]['value']
            customer_details['year'] = customer_info[5]['value']
            customer_details['mileage'] = customer_info[6]['value']
            customer_details['phone'] = customer_info[7]['value']
            customer_details['email'] = customer_info[8]['value']
            customer_details['min_price'] = customer_info[9]['value']
            customer_details['max_price'] = customer_info[10]['value']
            customer_details['price'] = customer_info[11]['value']
            customer_details['utm_campaign'] = customer_info[12]['value']
            customer_details['utm_source'] = customer_info[13]['value']
            customer_details['utm_medium'] = customer_info[14]['value']
            customer_details['utmContent'] = customer_info[15]['value']
            customer_details['utmCampaignId'] = customer_info[16]['value']
            customer_details['utmAdgroupId'] = customer_info[17]['value']
            return customer_details
        else:
            # return raw response text with the error message
            return res

    # See more detailed documentation for the respective Exponea Web API method per
    # https://docs.exponea.com/reference#system-time
    def exponea_get_time(self):

        api_url = "{}/track/v2/projects/{}/system/time".format(
            self.api_base_url,
            self.project_token
        )

        headers = {
            "Authorization": "".join(["Basic ", self.user_b64_hash_code]),
            "Content-type": "application/json"
        }

        response = requests.request("GET", api_url, headers=headers)

        # response.text would look like,
        # {"success":true,"errors":[],"time":1613467542.5262282}
        res = response.json()

        time_str = res["time"]

        return time_str

    # See more details information about the repsective Web API 
    # https://docs.exponea.com/reference#export-one-customer
    def exponea_get_customer_events(self, customer_id: str):
        api_url = "{}/data/v2/projects/{}/customers/export-one".format(
            self.api_base_url,
            self.project_token
        )

        payload = {
            "customer_ids": {"cookie": customer_id},
        }

        # "Authorization": "Basic/Token <basic auth token/public token>",
        headers = {
            "Authorization": "".join(["Basic ", self.user_b64_hash_code]),
            "Content-type": "application/json"
        }

        response = requests.request("POST", api_url, json=payload, headers=headers)
        res = response.json()

        return res


if __name__ == "__main__":

    """ Config parser
    """
    script_path = os.path.dirname(os.path.abspath(__file__))
    cfg_path = os.path.join(script_path, 'config.cfg')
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

        # run Exponea Web API Queries
        #customer_cookie = "87792bbe-dfb4-4e59-99d3-a421fcab4c0c"
        customer_cookie = 'a227f71f-0c36-4423-a3a6-ba54a0089da9'
        
        exapi = ExponeaAPIReader(parsed_config)
        
        print("Getting a customer events via Exponea Web API:")
        customer_events = exapi.exponea_get_customer_events(customer_cookie)

        ec = ExponeaCustomer(customer_events)
        print("Quote events:")
        print(ec.quote_events)
        print("-------------------------------")

        quotes_df = data_utils.event_list_to_df(ec.quote_events)
        print("----------- Quotes data --------------------")
        print(quotes_df.head())
        print("------------ End of Quotes data -------------------")
        # subset the last row

        quotes_df = quotes_df.tail(1).reset_index()
        print(quotes_df.info())

        browser = quotes_df['browser'][0]
        print("Browser: ", browser)
        device = quotes_df['device'][0]
        print("device: ", device)
        os = quotes_df['os'][0]
        print("os: ", os)
        if 'quote_Price' in quotes_df.columns:
            quote_price = float(quotes_df['quote_Price'][0])
        else:
            quote_price = int ( (int(quotes_df['quote_PriceMax'][0]) + int(quotes_df['quote_PriceMin'][0]) ) / 2)
        print("quote_price: ", quote_price)
        quote_make = quotes_df['quote_make'][0]
        quote_mileage = int(quotes_df['quote_mileage'][0])
        quote_model = quotes_df['quote_model'][0]
        quote_phone = misc_utils.process_phone(quotes_df['quote_phone'][0])
        if 'quote_utmMedium' in quotes_df.columns:
            quote_utmmedium = quotes_df['quote_utmMedium'][0]
        else:
            quote_utmmedium = 'Not specified'
        print("quote_utmmedium: ", quote_utmmedium)
        quote_utmsource = quotes_df['quote_utmSource'][0]
        if 'quote_utmCampaign' in quotes_df.columns:
            quote_utmcampaign = quotes_df['quote_utmCampaign'][0]
        else:
            quote_utmcampaign = 'Not specified'
        print("quote_utmcampaign: ", quote_utmcampaign)

        print("-------------------------------")
        print("Session end events:")
        print(ec.session_end_events)
        print("-------------------------------")

        session_end_df = data_utils.event_list_to_df(ec.session_end_events)
        print(session_end_df.info())
        print("----------- Session end data --------------------")
        print(session_end_df.head())
        print("------------ Session end data -------------------")

        # last session's attributes
        # subset the last row
        session_end_df = session_end_df.tail(1).reset_index()
        logging.debug("Wrapper::esxponea_customer_events_to_features >> got last session")
        logging.debug(["Wrapper::esxponea_customer_events_to_features >> session end df dimensions: ", session_end_df.shape])
        
        city = session_end_df['city'][0]
        duration = session_end_df['duration'][0]
        latitude = session_end_df['latitude'][0]
        longitude = session_end_df['longitude'][0]
        state = session_end_df['state'][0]

        if 'source' in session_end_df.columns:
            lead_source = session_end_df['source'][0]
        elif 'quote_utmSource' in quotes_df.columns:
            lead_source = quotes_df['quote_utmSource'][0]
        else:
            lead_source = 'Not specified'

        print("-------------------------------")
        print("Customer properties:")
        print(ec.customer_properties)

        

    except Exception as e:
        logging.error("Untrappable model wrapper runtime error: {}".format(e))
        raise e
