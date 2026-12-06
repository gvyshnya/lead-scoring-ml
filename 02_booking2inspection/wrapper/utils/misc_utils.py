#!/usr/bin/env python
"""Provides misc utilities needed by DS Model wrapper codebase.

"""

import logging
import pandas as pd
import numpy as np

import phonenumbers
import math

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["ORB", "George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

def comma_separated_strings_to_list(string):
  return [e.rstrip(" ").lstrip(" ") for e in list(filter(lambda x: x != "", string.split(",")))]

def exit_with_message(message):
  logging.error(message)
  exit()

# binning location submitted events into a categorical variable
def location_submitted(first_location_event_date: str) -> str:
  result = ''
  if not first_location_event_date or pd.isnull(first_location_event_date):
    result = 'Yes'
  else:
    result = 'No'
  return result

def process_phone(phone_number: str) -> str:
  result = ''
  if not phone_number or pd.isnull(phone_number):
    result = 'Not specified'
  else:
    try:
      z = phonenumbers.parse(phone_number, "MX")
      is_valid = phonenumbers.is_valid_number(z)
      if is_valid:
        result = 'Valid'
      else:
        result = 'Invalid'
    except:
      result = 'Invalid'
  return result

def get_canonical_string(input_value: str) -> str:
  result = input_value.title()
  return result

def fill_int_na(input_value: float) -> int:
  result = -1
  if np.isnan(input_value):
    result = 0
  else:
    result = math.ceil(input_value)
  return result

def fill_categorical_na(input_value: str) -> str:
  result = ''
  if not input_value or pd.isnull(input_value):
    result = 'Not specified'
  else:
    result = input_value
  return result

def process_consent(consent_time_stamp: str) -> str:
  result = ''
  if not consent_time_stamp or pd.isnull(consent_time_stamp):
    result = 'Not set'
  else:
    result = 'Set'
  return result

def set_car_age_by_year(year: int) -> float:
  latest_manufacturing_year = 2021

  car_age = 0.0
  car_age = latest_manufacturing_year - year + 0.5

  return car_age

def is_booked(booking_id: str) -> str:
  result = ''
  if not booking_id or pd.isnull(booking_id):
    result = 'Not booked'
  else:
    result = 'Booked'
  return result

def categorize_email_feature(input_value: float) -> str:
  result = "Yes"
  if np.isnan(input_value):
    result = "No"
  return result