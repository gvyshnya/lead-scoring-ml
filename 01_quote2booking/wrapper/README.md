# Overview

This is the home of the wrapper code for online Quote-to-Booking conversion forecasting model for Mexico (MX).

*Note*: it is under construction at the moment.

# Installation and Configuration Notes

In order to enable the majority of the capabilities of this wrapper application, you should acquire the appropriate Google Cloud Platform's credential file for a service account capable of extracting data from

- 'abc-bi-prod' project 
- Exponea datasets project (maintained by Exponea team)

For obvious security reason, it is not the part of the current repo. Please contact George Vyshnya (orb@abc.com) to obtain such a credentials file.

It should be placed into the root of the folder where you deploy the replica of the wrapper codebase locally.

*Note:* See *config.cfg*, 'BIGQUERY' section, for the setting where the file name of such a credentials file provided.