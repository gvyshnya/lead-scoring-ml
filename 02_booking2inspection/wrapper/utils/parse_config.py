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


def parse(config):
    parsed_config = {}

    # MODEL
    if config.has_section("MODEL"):
        if config.has_option("MODEL", "MODEL_DIR"):
            parsed_config["model_dir"] = config["MODEL"]["MODEL_DIR"]
        else:
            misc_utils.exit_with_message(">> Required option 'MODEL_DIR' doesn't exist in config\nExiting..")
        if config.has_option("MODEL", "MODEL_ID"):
            parsed_config["model_id"] = config["MODEL"]["MODEL_ID"]
        else:
            misc_utils.exit_with_message(">> Required option 'MODEL_ID' doesn't exist in config\nExiting..")
    else:
        misc_utils.exit_with_message(">> Required section 'MODEL' doesn't exist in config\nExiting..")

    # LOGGING
    if config.has_section("LOGGING"):
        if config.has_option("LOGGING", "LEVEL"):
            parsed_config["logging_level"] = config["LOGGING"]["LEVEL"]
    else:
        misc_utils.exit_with_message(">> Required section 'LOGGING' doesn't exist in config\nExiting..")
    
    # STATISTICAL_METRICS - optional
    if config.has_section("STATISTICAL_METRICS"):
        if config.has_option("STATISTICAL_METRICS", "ENABLE_STAT_METRICS"):
            parsed_config["statistic_metrics_enabled"] = config["STATISTICAL_METRICS"]["ENABLE_STAT_METRICS"]
        if config.has_option("STATISTICAL_METRICS", "START_OF_LOOKBACK_INTERVAL"):
            parsed_config["start_of_lookback_interval"] = config["STATISTICAL_METRICS"]["START_OF_LOOKBACK_INTERVAL"]
        if config.has_option("STATISTICAL_METRICS", "MIN_OBSERVATIONS"):
            parsed_config["min_observations_for_statistics"] = config["STATISTICAL_METRICS"]["MIN_OBSERVATIONS"]
    
    return parsed_config
