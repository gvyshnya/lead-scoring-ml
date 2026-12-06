#!/usr/bin/env python
"""This is the module to generate the CSV file used in fetching the car statistics data as a local CSV file

"""

import os
import configparser
import logging
import datetime as dt
import pandas as pd

import utils.misc_utils as misc_utils
import utils.parse_config as parse_config

from bq_data_reader import BigQueryReader

SINCE_DATE = '2020-06-30 23:59:59'

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["ORB, George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

if __name__ == "__main__":
    start_time = dt.datetime.now()
    print("Started at ", start_time)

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
    
    # Parse config as well as do the machinery of the main flow
    try:
        parsed_config = parse_config.parse(config)

        script_path = os.path.dirname(os.path.abspath(__file__))

        bq_reader = BigQueryReader(parsed_config)

        stat_df = bq_reader.get_car_stats_since_date(SINCE_DATE)

        stat_file_output_path = os.path.join(
            script_path,
            "car_stats.csv"
        )

        stat_df.to_csv(stat_file_output_path, index=False)

        print('We are done. That is all, folks!')
        finish_time = dt.datetime.now()
        print("Finished at ", finish_time)
        elapsed = finish_time - start_time
        print("Elapsed time: ", elapsed)
    except Exception as e:
        print("Untrappable runtime error: {}".format(e))
        finish_time = dt.datetime.now()
        print("Crashed at ", finish_time)
        elapsed = finish_time - start_time
        print("Elapsed time: ", elapsed)
        raise e
