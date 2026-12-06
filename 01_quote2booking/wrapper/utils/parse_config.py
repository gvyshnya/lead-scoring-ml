#!/usr/bin/env python
"""Provides capability to parse DS Model wrapper config files.

"""

import os
from enum import Enum
from . import misc_utils

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["ORB, George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

# supported out-of-sample data extraction methods
class OosDataExtractionMethod(Enum):
    BIGQUERY = 1
    EXPONEA_API = 2


def parse(config):
    parsed_config = {}

    # DATA
    if config.has_section("DATA"):
        if config.has_option("DATA", "PATH"):
            parsed_config["path_to_data"] = config["DATA"]["PATH"]
        else:
            misc_utils.exit_with_message(">> Required option 'PATH' doesn't exist in config\nExiting..")
        if config.has_option("DATA", "TRAIN_DATA"):
            parsed_config["train_set"] = config["DATA"]["TRAIN_DATA"]
        else:
            misc_utils.exit_with_message(">> Required option 'TRAIN_DATA' doesn't exist in config\nExiting..")
        if config.has_option("DATA", "EXPONEA_EMAIL_DATA"):
            parsed_config["exponea_email_data"] = config["DATA"]["EXPONEA_EMAIL_DATA"]
        else:
            misc_utils.exit_with_message(">> Required option 'EXPONEA_EMAIL_DATA' doesn't exist in config\nExiting..")
        if config.has_option("DATA", "QUOTE_TO_BOOKING_DATA"):
            parsed_config["quote_to_booking_data"] = config["DATA"]["QUOTE_TO_BOOKING_DATA"]
        else:
            misc_utils.exit_with_message(">> Required option 'QUOTE_TO_BOOKING_DATA' doesn't exist in config\nExiting..")
    else:
        misc_utils.exit_with_message(">> Required section 'DATA' doesn't exist in config\nExiting..")

    # MODEL
    if config.has_section("MODEL"):
        if config.has_option("MODEL", "MODEL_DIR"):
            parsed_config["model_dir"] = config["MODEL"]["MODEL_DIR"]
        else:
            misc_utils.exit_with_message(">> Required option 'MODEL_DIR' doesn't exist in config\nExiting..")

        if config.has_option("MODEL", "FORCE_REPLACE"):
            parsed_config["force_replace"] = True if config["MODEL"]["FORCE_REPLACE"] == "True" else False
        else:
            misc_utils.exit_with_message(">> Required option 'FORCE_REPLACE' doesn't exist in config\nExiting..")
        
        if config.has_option("MODEL", "MODEL_ID"):
            parsed_config["model_id"] = config["MODEL"]["MODEL_ID"]
        else:
            misc_utils.exit_with_message(">> Required option 'MODEL_ID' doesn't exist in config\nExiting..")
    else:
        misc_utils.exit_with_message(">> Required section 'MODEL' doesn't exist in config\nExiting..")

    # TRAINING
    if config.has_section("TRAINING"):
        if config.has_option("TRAINING", "RANDOM_SEED"):
            parsed_config["random_seed"] = int(config["TRAINING"]["RANDOM_SEED"])
        if config.has_option("TRAINING", "X") and config.has_option("TRAINING", "Y"):
            parsed_config["independent_variables"] = misc_utils.comma_separated_strings_to_list(
                config["TRAINING"]["X"])
            parsed_config["target_variable"] = config["TRAINING"]["Y"]
        if config.has_option("TRAINING", "START_DATE_OF_TRAINING_DATA"):
            parsed_config["training_start_date"] = config["TRAINING"]["START_DATE_OF_TRAINING_DATA"]
        if config.has_option("TRAINING", "END_DATE_OF_TRAINING_DATA"):
            parsed_config["training_end_date"] = config["TRAINING"]["END_DATE_OF_TRAINING_DATA"]
    else:
        misc_utils.exit_with_message(">> Required section 'TRAINING' doesn't exist in config\nExiting..")

    # TEST
    if config.has_section("TEST"):
        if config.has_option("TEST", "REPORTS_DIR"):
            parsed_config["reports_dir"] = config["TEST"]["REPORTS_DIR"]
    else:
        misc_utils.exit_with_message(">> Required section 'TEST' doesn't exist in config\nExiting..")

    # COLUMN_TYPES
    if config.has_section("COLUMN_TYPES"):
        parsed_config["column_types"] = config["COLUMN_TYPES"]
    else:
        misc_utils.exit_with_message(">> Required section 'COLUMN_TYPES' doesn't exist in config\nExiting..")

    # PREDICTION
    if config.has_section("PREDICTION"):
        if config.has_option("PREDICTION", "FEATURE_EXTRACTION_METHOD"):
            parsed_config["prediction_feature_extraction_method"] = config["PREDICTION"]["FEATURE_EXTRACTION_METHOD"]
    else:
        misc_utils.exit_with_message(">> Required section 'PREDICTION' doesn't exist in config\nExiting..")

    # LOGGING
    if config.has_section("LOGGING"):
        if config.has_option("LOGGING", "LEVEL"):
            parsed_config["logging_level"] = config["LOGGING"]["LEVEL"]
    else:
        misc_utils.exit_with_message(">> Required section 'LOGGING' doesn't exist in config\nExiting..")

    # BIGQUERY
    if config.has_section("BIGQUERY"):
        if config.has_option("BIGQUERY", "CREDENTIALS_FILE"):
            parsed_config["gcp_credentials_file"] = config["BIGQUERY"]["CREDENTIALS_FILE"]
        
        if config.has_option("BIGQUERY", "SQL_QUERY_PATH"):
            parsed_config["sql_query_path"] = config["BIGQUERY"]["SQL_QUERY_PATH"]
        
        if config.has_option("BIGQUERY", "MY_PROJECT_ID"):
            parsed_config["gcp_project_id"] = config["BIGQUERY"]["MY_PROJECT_ID"]
        else:
            misc_utils.exit_with_message(">> Required option 'MY_PROJECT_ID' doesn't exist in config\nExiting..")
    else:
        misc_utils.exit_with_message(">> Required section 'BIGQUERY' doesn't exist in config\nExiting..")

    # EXPONEA WEB REST API
    if config.has_section("EXPONEA_API"):
        if config.has_option("EXPONEA_API", "PROJECT_TOKEN"):
            parsed_config["exponea_project_token"] = config["EXPONEA_API"]["PROJECT_TOKEN"]
        if config.has_option("EXPONEA_API", "EXPONEA_API_USER_NAME"):
            parsed_config["exponea_api_user_name"] = config["EXPONEA_API"]["EXPONEA_API_USER_NAME"]
        if config.has_option("EXPONEA_API", "EXPONEA_API_USER_PASSWORD"):
            parsed_config["exponea_api_user_password"] = config["EXPONEA_API"]["EXPONEA_API_USER_PASSWORD"]
        if config.has_option("EXPONEA_API", "API_ENDPOINT_URL"):
            parsed_config["exponea_api_endpoint_url"] = config["EXPONEA_API"]["API_ENDPOINT_URL"]
    else:
        misc_utils.exit_with_message(">> Required section 'EXPONEA_API' doesn't exist in config\nExiting..")
    
    # STATISTICAL_METRICS - optional
    if config.has_section("STATISTICAL_METRICS"):
        if config.has_option("STATISTICAL_METRICS", "ENABLE_STAT_METRICS"):
            parsed_config["statistic_metrics_enabled"] = config["STATISTICAL_METRICS"]["ENABLE_STAT_METRICS"]
        if config.has_option("STATISTICAL_METRICS", "START_OF_LOOKBACK_INTERVAL"):
            parsed_config["start_of_lookback_interval"] = config["STATISTICAL_METRICS"]["START_OF_LOOKBACK_INTERVAL"]
        if config.has_option("STATISTICAL_METRICS", "MIN_OBSERVATIONS"):
            parsed_config["min_observations_for_statistics"] = config["STATISTICAL_METRICS"]["MIN_OBSERVATIONS"]
    
    return parsed_config
