#!/usr/bin/env python
"""This is the module to enable the quick testing the model wrapper on a sample car lead data data

"""

import os
import configparser

import utils.misc_utils as misc_utils
import utils.parse_config as parse_config

import wrapper as mw

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

# More of the recent customer_cookie values (post Jan 31, 2021)
"""
TBD

"""

# example of the out-of-sample data for the model wrapper testing
test_dict = {
    'make': 'Nissan',
    'model': 'Titan',
    'car_age': 7.5, 
    'mileage': 550020.0,
    'confirmed_booking': 1.0,
    'confirmed_booking_30min': 0.0,
    'invalid_email_evidence': 0.0,
    'surpressed_email_evidence': 0.0,
    'complained_email_evidence': 0.0,
    'reacted_email_evidence': 1.0,
    'cum_no_book': 3,
    'lead_price': 201000.0,
    'day_appointment_quote': 2.0,
    'day_appointment_created': 1.0,
    'num_of_doors': 4.0,
    'add_model': 'CrewCabPro4X',
    'air_con': 1, 
    'cd_player': 1,  
    'gps': 0,  
}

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

    # run prediction
    tester = mw.ModelWrapper(parsed_config)

    print(tester.predict(test_dict))
except Exception as e:
    print("Untrappable model wrapper error: {}".format(e))
    raise e
