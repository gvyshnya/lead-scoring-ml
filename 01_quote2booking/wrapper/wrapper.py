#!/usr/bin/env python
"""
This is the module with the model wrapper implementation to mimic the contract
to be implemented on the ML Backend Service end.

The wrapper operates on the contract specified below

#Input query dictionary:
{
    'customer_id': 'alpha_numeric_string_valiue'
}

#output prediction dictionary
prediction_data = {
    'conversion_probability': proba,
    'profitability': not_implemented_placeholder,
    'expected_gross_profit': not_implemented_placeholder,
    'expected_revenue': not_implemented_placeholder,
}

The generic operation flow is anticipated to be as follows

- We get customer_id as an input (it will be obtained from Exponea ultimately
- we get the feature attributes from Exponea per the customer_id, using Exponea Web API
- We do prediction with the pre-trained model
- We return prediction dictionary with the scoring results, 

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

# Import model-specific packages
from exponea_customer import ExponeaCustomer
from exponea_api_reader import ExponeaAPIReader

from utils.parse_config import OosDataExtractionMethod as oosdem

import utils.load_unload as load_unload
import utils.misc_utils as misc_utils
import utils.data_utils as data_utils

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
        """ It will predict the conversion of a certain online customer/lead based on its internal ID (as returned by Exponea)
        
        Keyword arguments:
        query_dict: Dict
        
        The example structure of the query_dict provided below
        {
            'customer_id': 'alpha_numeric_string_valiue'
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

            customer_cookie = query_dict.get('customer_id')
            
            # Model prediction flow goes here
            if self.config["prediction_feature_extraction_method"] == oosdem.BIGQUERY.name:
                # extract out-of-sample data per customer_id from BigQuery
                bq_reader = BigQueryReader(self.config)
                logging.debug("Wrapper >> predict: started fetching the out of sample data by customer_id...")

                internal_customer_id = bq_reader.get_exponea_internal_customer_id_by_cookie(customer_cookie)
                quote_df = bq_reader.get_exponea_data_by_customer_id(internal_customer_id)
                email_df = bq_reader.get_exponea_email_data_by_customer_id(internal_customer_id)

                logging.debug("Wrapper >> quotes DF:")
                logging.debug(quote_df.info())

                preproc = Preprocessor(self.config)

                # out-of-sample feature data for just one customer_id
                data = preproc.process_data(
                    raw_quote_data=quote_df,
                    email_features_data=email_df,
                    is_for_training = False,
                )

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

                # drop 'booked' column
                data.drop(['booked'], axis=1, inplace=True)

                logging.debug("Predictors dataframe info:")
                logging.debug(data.info())

                # extract key car attributes for the proxy statistical metrics calculations
                car_make = data['quote_make'][0]
                car_model = data['quote_model'][0]
                car_year = int(quote_df['quote_year'][quote_df.shape[0]-1])
                car_trim = quote_df['quote_trim'][quote_df.shape[0]-1]
 
                # predict class label probabilities
                proba_preds = model.predict_proba(data)

                # extract the probability of the leads to convert from
                # quote to booking (appointment) - it is the second dimension of
                # the numpy array with the predicted probabilities
                booked_proba = [proba_preds[i, 1] for i in range(proba_preds.shape[0]) ]

            else:
                # extract out-of-sample feature data per customer_id via Exponea Web API
                
                # Exponea Web API-based Out-of-Sample data for a customer to score is engaged
                exapi = ExponeaAPIReader(self.config)

                # note: here it accepts the customer ccokie ID rather then the internal Exponia's set
                # customer id
                customer_events = exapi.exponea_get_customer_events(customer_cookie)
                logging.info("Recieved customer events from Exponea Web REST API")

                exc_c = ExponeaCustomer(customer_events)
                logging.info("Parsed the customer events into JSON dictionary")

                features_df, car_trim, car_year = self.esxponea_customer_events_to_features(exc_c)
                logging.info("Prepared predictor features as a dataframe")

                logging.debug("Predictors dataframe info:")
                logging.debug(features_df.info())

                # extract key car attributes for the proxy statistical metrics calculations
                car_make = features_df['quote_make'][0]
                car_model = features_df['quote_model'][0]

                # set the random number generator to a consistent state
                np.random.seed(1)

                # predict class label probabilities
                proba_preds = model.predict_proba(features_df)

                # extract the probability of the leads to convert from
                # quote to booking (appointment) - it is the second dimension of
                # the numpy array with the predicted probabilities
                booked_proba = [proba_preds[i, 1] for i in range(proba_preds.shape[0]) ]

            profitability = not_implemented_placeholder
            expected_gross_profit = not_implemented_placeholder
            expected_revenue = not_implemented_placeholder

            if self.config['statistic_metrics_enabled'] == 'True':
                # calculate statistical proxy metrics:
                # - profitability (average margin)
                # - expected_gross_profit - avg(selling price - transaction closure (purchase) price)
                # - expected_revenue - avg(selling price to be paid by a dealer)
                if self.config["prediction_feature_extraction_method"] == oosdem.EXPONEA_API.name:
                    bq_reader = BigQueryReader(self.config)

                logging.debug("Wrapper >> predict: started data for stats proxy calculations...")
                
                # calculate the aggregated historical statistics by
                # car make, model, trim and year of manufacturing
                stats_df = bq_reader.get_car_stats_by_model_make_trim_year(
                    car_make=car_make,
                    car_model=car_model,
                    car_year=car_year,
                    car_trim=car_trim,
                    start_of_stat_interval=self.config['start_of_lookback_interval']
                )

                # check if record count = 0 or stats_df['car_count'][0] < MIN_OBSERVATIONS
                if stats_df.shape[0] > 0 and \
                    int(stats_df['car_count'][0]) >= int(self.config['min_observations_for_statistics']):

                    profitability = stats_df['avg_margin'][0] 
                    expected_gross_profit = stats_df['avg_selling_price'][0] - stats_df['avg_purchase_price'][0]
                    expected_revenue = stats_df['avg_selling_price'][0]

                    if profitability < 0:
                        # in case of inconsistnet data returned from the CMS database of abc Autos platform
                        profitability = not_implemented_placeholder
                else:
                    # insufficient historical statistics by
                    # car make, model, trim and year of manufacturing - therefore we attmpt to calculate it by
                    # car make, model, and year of manufacturing
                    stats2_df = bq_reader.get_car_stats_by_model_make_trim_year(
                        car_make=car_make,
                        car_model=car_model,
                        car_year=car_year,
                        car_trim=car_trim,
                        start_of_stat_interval=self.config['start_of_lookback_interval']
                    )
                    if stats2_df.shape[0] > 0 and \
                        int(stats2_df['car_count'][0]) >= int(self.config['min_observations_for_statistics']):

                        profitability = stats2_df['avg_margin'][0] 
                        expected_gross_profit = stats2_df['avg_selling_price'][0] - stats_df['avg_purchase_price'][0]
                        expected_revenue = stats2_df['avg_selling_price'][0]

                        if profitability < 0:
                            # in case of inconsistnet data returned from the CMS database of abc Autos platform
                            profitability = not_implemented_placeholder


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
    
    def esxponea_customer_events_to_features(self, ec: ExponeaCustomer):
        quotes_df = data_utils.event_list_to_df(ec.quote_events)
        session_end_df = data_utils.event_list_to_df(ec.session_end_events)
        campaign_df = data_utils.event_list_to_df(ec.campaign_events)

        # convert quote year and mileage to numeric format
        quotes_df[["quote_year", "quote_mileage"]] = quotes_df[["quote_year", "quote_mileage"]].apply(pd.to_numeric)

        logging.debug("Wrapper::esxponea_customer_events_to_features >> casted 'quote_year', 'quote_mileage' to num")

        # last quote's attributes - we can rely on the last index in the dataframe due to the manner Exponea API returns the data (sorted by the timestamp, asc)
        last_quote_df = quotes_df.tail(1).reset_index()

        browser = last_quote_df['browser'][0]
        device = last_quote_df['device'][0]
        os = last_quote_df['os'][0]
        if 'quote_Price' in last_quote_df.columns:
            quote_price = float(last_quote_df['quote_Price'][0])
        else:
            quote_price = int ( (int(last_quote_df['quote_PriceMax'][0]) + int(last_quote_df['quote_PriceMin'][0]) ) / 2)
        quote_make = last_quote_df['quote_make'][0]
        quote_mileage = int(last_quote_df['quote_mileage'][0])
        quote_model = last_quote_df['quote_model'][0]
        quote_phone = misc_utils.process_phone(last_quote_df['quote_phone'][0])
        if 'quote_utmMedium' in last_quote_df.columns:
            quote_utmmedium = last_quote_df['quote_utmMedium'][0]
        else:
            quote_utmmedium = 'Not specified'
        quote_utmsource = last_quote_df['quote_utmSource'][0]
        if 'quote_utmCampaign' in last_quote_df.columns:
            quote_utmcampaign = last_quote_df['quote_utmCampaign'][0]
        else:
            quote_utmcampaign = 'Not specified'

        quote_year = int(last_quote_df['quote_year'][0])

        logging.debug("Wrapper::esxponea_customer_events_to_features >> extracted last quote attributes")


        # last session's attributes
        # subset the last row
        session_end_df = session_end_df.tail(1).reset_index()
        logging.debug("Wrapper::esxponea_customer_events_to_features >> got last session")
        logging.debug(["Wrapper::esxponea_customer_events_to_features >> session end df dimensions: ", session_end_df.shape])
        
        city = session_end_df['city'][0]
        duration = session_end_df['duration'][0]
        latitude = float(session_end_df['latitude'][0])
        longitude = float(session_end_df['longitude'][0])
        state = session_end_df['state'][0]

        if 'source' in session_end_df.columns:
            lead_source = session_end_df['source'][0]
        elif 'quote_utmSource' in last_quote_df.columns:
            lead_source = last_quote_df['quote_utmSource'][0]
        else:
            lead_source = 'Not specified'

        logging.debug("Wrapper::esxponea_customer_events_to_features >> extracted last session attributes")

        location_submitted = 'No'
        location_event_count = 0

        if len(ec.location_submitted_events) > 0:
            location_submitted = 'Yes'
            location_event_count = len(ec.location_submitted_events)

            locations_df = data_utils.event_list_to_df(ec.location_submitted_events)

            # grab the latest location submitted event
            locations_df = locations_df.tail(1).reset_index()

            latitude = float(locations_df['lat'][0])
            longitude = float(locations_df['lng'][0])

            logging.debug("Wrapper::esxponea_customer_events_to_features >> updated geo coordinates from location submitted event")

        logging.debug("Wrapper::esxponea_customer_events_to_features >> extracted location submitted attributes")

        # filter email only events
        campaign_df = campaign_df[campaign_df['action_type'] == 'email']
        
        logging.debug("Wrapper::esxponea_customer_events_to_features >> filtered email campaign events")

        # extract email-related feature

        complained_email_evidence = 'No'
        invalid_email_evidence = 'No'
        surpressed_email_evidence = 'No'
        reacted_email_evidence = 'No'

        # get unique statuses of email campaign events
        email_statuses = campaign_df['status'].unique().tolist()
        for e_status in email_statuses:
            if e_status in ['soft_bounced', 'dropped', 'hard_bounced', 'bounced']:
                invalid_email_evidence = 'Yes'
            if e_status in ['suppressed']:
                surpressed_email_evidence = 'Yes'
            if e_status in ['complained', 'preblocked', 'unsubscribed']:
                complained_email_evidence = 'Yes'
            if e_status in ['clicked', 'opened']:
                reacted_email_evidence = 'Yes'

        # quote-related calculations
        logging.debug('Wrapper >> About to start calculations for features based on the raw Quote event data')

        # total number of quotes
        total_number_of_quotes = quotes_df.shape[0]

        logging.debug(['Wrapper >> total_number_of_quotes: ', str(total_number_of_quotes)])

        if total_number_of_quotes > 1:

            # get diff between each quote, NA means it was first quote
            quotes_df['quote_time_diff'] = quotes_df.timestamp.diff() / pd.Timedelta(hours=1)

            logging.debug('Wrapper >> calculated quote time diff: ')

            # time diff from the previous quote, for the latest one
            quote_time_diff = quotes_df['quote_time_diff'][quotes_df.shape[0]-1]
            logging.debug(['Wrapper >> quote_time_diff: ', str(quote_time_diff)])

            # average time diff between the quotes
            avg_quote_time_diff = quotes_df["quote_time_diff"].mean()

            # max time diff between the quotes
            max_quote_time_diff = quotes_df["quote_time_diff"].max()
        else:
            # if a customer has just one quote, we assign the cumulative quote-related features to 0
            quote_time_diff = 0
            avg_quote_time_diff = 0
            max_quote_time_diff = 0

        # num_of_unique_cars_quoted - related calculations

        # create a unique car key
        quotes_df['model_trim_year'] = quotes_df['quote_model'] + '_' + quotes_df['quote_trim']+ '_'+ quotes_df['quote_year'].astype(int).astype(str)
        logging.debug(['Wrapper >> model_trim_year: ', quotes_df['model_trim_year'].values])
        
        model_trim_year_list = quotes_df['model_trim_year'].unique().tolist()
        num_of_unique_cars_quoted = len(model_trim_year_list)

        # prepare feature input dictionary for this customer id
        customer_features = {
            'quote_model': quote_model, # to be extracted from the most recent quote
            'duration': duration, # to be extracted from the most recent quote
            'num_of_unique_cars_quoted': num_of_unique_cars_quoted, # to be calculated
            'quote_utmcampaign': quote_utmcampaign, # to be extracted from the most recent quote, to be imputed further
            'city': city, # to be extracted from the most recent quote, to be imputed further
            'longitude': longitude,	# to be extracted from the most recent session, to be updated from locationSubmitted, if available
            'quote_time_diff': quote_time_diff, # to be calculated
            'reacted_email_evidence': reacted_email_evidence, # to be calculated based on campaign events
            'avg_quote_time_diff': avg_quote_time_diff, # to be calculated
            'max_quote_time_diff': max_quote_time_diff, # to be calculated
            'quote_utmsource': quote_utmsource, # to be extracted from the most recent quote, to be imputed further
            'latitude': latitude,	# to be extracted from the most recent session, to be updated from locationSubmitted, if available
            'quote_mileage': quote_mileage, # to be extracted from the most recent quote
            'cum_no_quote':	total_number_of_quotes, # to be calculated
            'car_utilization': round(quote_mileage/misc_utils.set_car_age_by_year(quote_year), 6),	# to be calculated based on the data from the last quote
            'car_age':	misc_utils.set_car_age_by_year(quote_year), # to be calculated based on the data from the last quote
            'quote_phone':	quote_phone, # to be extracted from the most recent quote, then categorized
            'quote_price': quote_price, # to be extracted from the most recent quote
            'quote_utmmedium': quote_utmmedium, # to be extracted from the most recent quote
            'device': device,	# to be extracted from the most recent quote
            'state': state, 	# to be extracted from the most recent quote
            'quote_make':	quote_make, 	# to be extracted from the most recent quote
            'invalid_email_evidence': invalid_email_evidence, # to be calculated
            'location_event_count': location_event_count, # to be calculated
            'source': lead_source, # to be extracted from the most recent quote
            'os': os, # to be extracted from the most recent quote
            'location_submitted': location_submitted,	# to be calculated
            'complained_email_evidence': complained_email_evidence,	# to be calculated
            'browser':	browser, # to be extracted from the most recent quote
            'surpressed_email_evidence': surpressed_email_evidence,	# to be calculated
        }

        logging.debug("Wrapper >> Feature values: ")
        logging.debug(customer_features)

        # prepare the feature output as a 1-row dataframe
        feature_df = pd.DataFrame.from_dict(customer_features,orient='index').T

        logging.debug('Wrapper >> prepared the feature dataframe')

        # convert appropriate columns to numeric
        num_cols =  [
            'car_utilization', 'quote_time_diff', 'car_age', 
            'num_of_unique_cars_quoted', 'duration', 'quote_price', 'avg_quote_time_diff', 
            'location_event_count', 'max_quote_time_diff', 'quote_mileage', 'cum_no_quote',
            'longitude', 'latitude'
        ]
        for col in num_cols:
            feature_df[col] = pd.to_numeric(feature_df[col], downcast="float")


        # detect categorical variables, put to the list
        cat_var = feature_df.columns[feature_df.dtypes == 'object'].to_list()

        # cast categorical values to pd categorical  type - 
        # that's is the input requirement of LightGBM as for the cat predictors
        feature_df[cat_var] = feature_df[cat_var].astype('category')

        car_trim = last_quote_df['quote_trim'][0]

        return feature_df, car_trim, quote_year