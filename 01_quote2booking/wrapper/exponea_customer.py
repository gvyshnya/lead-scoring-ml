#!/usr/bin/env python
"""This is the module to parse the single customer properties and events returned by
Exponea Web API, ... methods, as a JSON dictionary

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

import utils.misc_utils as misc_utils
import utils.parse_config as parse_config

from typing import Dict
from enum import Enum

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

# supported out-of-sample data extraction methods
class ExponeaEvent(str, Enum):
    APPOINTMENT_UPDATE = 'appointmentUpdate'
    BANNER = 'banner'
    BOOKED = 'booked'
    BOOKING_CONFIRMED_OFFLINE = 'bookingConfirmed_offline'
    CAMPAIGN = 'campaign'
    FIRST_QUOTE = 'First Quote'
    FIRST_SESSION = 'first_session'
    MERGE = 'merge'
    LEAD_UPDATE = 'leadUpdate'
    LOCATION_SUBMITTED = 'locationSubmitted'
    PAGE_VISIT = 'page_visit'
    QUOTE = 'quote'
    SESSION_START = 'session_start'
    SESSION_END = 'session_end'
    SHOW_UP = 'showUp'
    
class ExponeaCustomer():
    def __init__(self, customer_dict: Dict):
        try:
            self._customer_properties = customer_dict['properties']
            self._created = customer_dict['created']

            id_dict = customer_dict['ids']
            self._cookies = id_dict['cookie']
            self._google_analytics_id = id_dict['google_analytics']
            self._lead_id = id_dict['leadId']
            self._success = customer_dict['success']

            # collection of the raw events as returned by Exponea Web API
            self._events = customer_dict['events']

            # create also the event collections by event types

            self._appointment_update_events = []
            self._banner_events = []
            self._booked_events = []
            self._booking_confirmed_offline_events = []
            self._campaign_events = []
            self._first_quote_events = []
            self._first_session_events = []
            self._merge_events = []
            self._lead_update_events = []
            self._location_submitted_events = []
            self._page_visit_events = []
            self._quote_events = []
            self._session_start_events = []
            self._session_end_events = []
            self._show_up_events = []

            for event in self._events:
                if event['type'] == ExponeaEvent.APPOINTMENT_UPDATE.value:
                    self._appointment_update_events.append(event)
                elif event['type'] == ExponeaEvent.BANNER.value:
                    self._banner_events.append(event)
                elif event['type'] == ExponeaEvent.BOOKED.value:
                    self._booked_events.append(event)
                elif event['type'] == ExponeaEvent.BOOKING_CONFIRMED_OFFLINE.value:
                    self._booked_events.append(event)
                elif event['type'] == ExponeaEvent.CAMPAIGN.value:
                    self._campaign_events.append(event)
                elif event['type'] == ExponeaEvent.FIRST_QUOTE.value:
                    self._first_quote_events.append(event)
                elif event['type'] == ExponeaEvent.FIRST_SESSION.value:
                    self._first_session_events.append(event)
                elif event['type'] == ExponeaEvent.MERGE.value:
                    self._merge_events.append(event)
                elif event['type'] == ExponeaEvent.LEAD_UPDATE.value:
                    self._lead_update_events.append(event)
                elif event['type'] == ExponeaEvent.PAGE_VISIT.value:
                    self._page_visit_events.append(event)
                elif event['type'] == ExponeaEvent.QUOTE.value:
                    self._quote_events.append(event)
                elif event['type'] == ExponeaEvent.SESSION_START.value:
                    self._session_start_events.append(event)
                elif event['type'] == ExponeaEvent.SESSION_END.value:
                    self._session_end_events.append(event)
                elif event['type'] == ExponeaEvent.SHOW_UP.value:
                    self._show_up_events.append(event)
                elif event['type'] == ExponeaEvent.LOCATION_SUBMITTED.value:
                    self._location_submitted_events.append(event)

        except Exception as e:
            raise e
    
    @property
    def lead_id(self):
        """I'm the '_lead_id' property."""
        return self._lead_id
    
    @property
    def customer_properties(self):
        """I'm the '_customer_properties' property."""
        return self._customer_properties

    @property
    def created(self):
        """I'm the 'created' property."""
        return self._created
    
    @property
    def success(self):
        """I'm the 'success' property."""
        return self._success
    
    @property
    def cookies(self):
        """I'm the 'cookies' property."""
        return self.cookies

    @property
    def google_analytics_id(self):
        """I'm the 'google_analytics_id' property."""
        return self._google_analytics_id
    
    @property
    def events(self):
        """I'm the 'events' property."""
        return self._events

    @property
    def appointment_update_events(self):
        """I'm the 'appointment_update_events' property."""
        return self._appointment_update_events

    @property
    def location_submitted_events(self):
        """I'm the 'ocation_submitted_events' property."""
        return self._location_submitted_events

    @property
    def banner_events(self):
        """I'm the 'banner_events' property."""
        return self._banner_events

    @property
    def booked_events(self):
        """I'm the 'booked_events' property."""
        return self._booked_events

    @property
    def booking_confirmed_offline_events(self):
        """I'm the 'booking_confirmed_offline_events' property."""
        return self._booking_confirmed_offline_events

    @property
    def campaign_events(self):
        """I'm the 'campaign_events' property."""
        return self._campaign_events

    @property
    def first_quote_events(self):
        """I'm the 'campaign_events' property."""
        return self._first_quote_events

    @property
    def first_session_events(self):
        """I'm the 'campaign_events' property."""
        return self._first_session_events

    @property
    def merge_events(self):
        """I'm the 'merge_events' property."""
        return self._merge_events

    @property
    def lead_update_events(self):
        """I'm the 'lead_update_events' property."""
        return self._lead_update_events
    
    @property
    def page_visit_events(self):
        """I'm the 'page_visit_events' property."""
        return self._page_visit_events
    
    @property
    def quote_events(self):
        """I'm the 'quote_events' property."""
        return self._quote_events

    @property
    def session_start_events(self):
        """I'm the 'session_start_events' property."""
        return self._session_start_events
    
    @property
    def session_end_events(self):
        """I'm the 'session_end_events' property."""
        return self._session_end_events
    
    @property
    def show_up_events(self):
        """I'm the 'show_up_events' property."""
        return self._show_up_events