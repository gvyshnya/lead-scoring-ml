#!/usr/bin/env python
"""This is the module to enable the quick testing the model wrapper on a sample customer_id data

"""

import os
import configparser

import utils.misc_utils as misc_utils
import utils.parse_config as parse_config

import wrapper as mw

__author__ = "George Vyshnya"
__copyright__ = "Copyright reducted"
__credits__ = ["ORB, George Vyshnya"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

# More of the recent customer_cookie values (post Jan 31, 2021)
"""
SELECT distinct i.internal_customer_id, i.id_value as cookie
FROM `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.customers_external_ids`  i
JOIN `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.quote` q
ON q.internal_customer_id	= i.internal_customer_id
WHERE 
q.timestamp > '2021-01-31 23:59:59'
AND id_name = 'cookie'
LIMIT 100

"""

# - More cookies to use
# 87792bbe-dfb4-4e59-99d3-a421fcab4c0c
# cedd0a11-5d68-4f24-abaf-802115c3b2b8
# 727721a8-101a-4bd0-a9e7-a2eaf0ba29c5
# 043338c6-aeff-4eea-a261-8d5dc9d713c7
# 7b6794f2-3a11-4294-a67e-a3630e236c07
# eca8adb5-8c17-45a8-9829-76cdb8cf9e16
# fce0990e-725a-4928-9cee-35f10f953140
# 856c077b-1205-4e9a-9f22-762c3eb34874
# b6527090-1686-4da8-af93-d50b8eae47dc
# 5471e6fb-72e9-4702-8c1b-86dc54d0078f
# 8de570a1-6df9-4d10-9746-9a037aeb8bae
# 5317a497-c6da-476e-b4c6-cb9acb4da54a
# b066fd64-3543-4772-b5c7-51abcef9a4bf
# 2fed53f0-1a2d-4fd6-9fac-1ea33d1f9948
# 745bad63-c6c0-4c11-ab63-9e6aa2b9cf0e
# 5954630d-74bf-4fe6-aea8-a3dd720e5f49
# ccc06be0-b3da-47c6-974e-f912e5a715cf
# eae5c10e-e682-4f48-99d2-43083f440f0b
# b92843ca-5405-4ca6-b419-f6d6dab84fd2
# 99da824d-f183-4da2-9b30-1d8a0d502cad
# a83666e4-7c38-4b21-acfb-2a9136fe9000
# f3829486-49b0-438d-b489-caa5d6acad07
# 7798f5f4-fe74-11e9-8cd0-3236e9d2f0e1
# e0270eda-a000-4a87-b1f7-f06d704e788b
# 4da65cd1-bdc5-4e01-aaad-4ad83050496a
# 69bed44d-d804-4024-a12c-71ab9df47b92
# 02e50300-1ad3-4096-ab81-c1e0361d6ffd
# 65c72c43-9f23-4b36-bf92-aa555391e1c0
# 00c9d764-d091-4d5e-beb6-16491fe90aa5
# a227f71f-0c36-4423-a3a6-ba54a0089da9
# 77611c14-eddf-4306-a003-f2bcf7f33801
# 7ce4af66-34b8-4591-b3de-80767ae7587d
# 58d7565e-4c46-4570-a2cd-6d3f5688e419
# a7836d1e-0c2e-416c-a6c7-a80593524094

# dc7fb01d-4e7b-426c-9fa8-2f14b7df0253
# 3333580c-c9c7-40e6-bfc5-2448c6fcf50f

customer_cookie = "87792bbe-dfb4-4e59-99d3-a421fcab4c0c"

test_dict = {
    'customer_id': customer_cookie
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
    logging.error("Untrappable model wrapper error: {}".format(e))
    raise e
