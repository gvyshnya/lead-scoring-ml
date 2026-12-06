# Overview

This part of the repo contains the artifacts and assets related to online Booking (Appointment)-to-Inspection conversion (show-up) forecasting model for Mexico (MX).

# Final Model Wrapper

`./wrapper` subfolder is where the final ML model wrapper assets have been committed. 

**wrapper.py** is the main Web API Wrapper module.

**test_wrapper.py** provides the capability to test the model out-of-sample scoring via passing a single car lead to score.

## ML Model Input

The model expects the following feature attributes to arrive for every car lead to score

```
{
    'make': 'alpha_numeric_string_valiue',
    'model': 'alpha_numeric_string_valiue',
    'car_age': arbitrary_float_value, 
    'mileage': arbitrary_float_value,
    'confirmed_booking': 0.0 or 1.0 flag value,
    'confirmed_booking_30min': 0.0 or 1.0 flag value,
    'invalid_email_evidence': 0.0 or 1.0 flag value,
    'surpressed_email_evidence': 0.0 or 1.0 flag value,
    'complained_email_evidence': 0.0 or 1.0 flag value,
    'reacted_email_evidence': 0.0 or 1.0 flag value,
    'cum_no_book': arbitrary_int_value, 
    'lead_price': arbitrary_float_value,
    'day_appointment_quote': arbitrary_float_value,
    'day_appointment_created': arbitrary_float_value,
    'num_of_doors': arbitrary_float_value,
    'add_model': 0/1 int flag value,
    'air_con': 0/1 int flag value,  
    'cd_player': 0/1 int flag value, 
    'gps': 0/1 int flag value, 
}
```
More detailed explanation of each of the input  features is provided below

| Feature Name      | Description | Data Type               |
| :---              |    :----:   |          ---:           |
| make              | Car Make    | Arbitrary string value  |
| model             | Car Model   | Arbitrary string value  |
| car_age           | The car age | Arbitrary float value   |
| mileage           | The car mileage | Arbitrary string value  |
| confirmed_booking | The flag to indicate if the booking is explicitly confirmed by a customer (based on CRM data)            | 0.0 or 1.0 flag value   |
| confirmed_booking_30min | The flag to indicate if the booking is explicitly confirmed with a customer (based on CRM data)      | 0.0 or 1.0 flag value   |
| invalid_email_evidence | The flag to indicate if there is at least one Exponea campaign event of *'soft_bounced', 'dropped', 'hard_bounced', or 'bounced'* types registered for the customer's event       | 0.0 or 1.0 flag value   |
| surpressed_email_evidence |  The flag to indicate if there is at least one Exponea campaign event of *'suppressed'* type registered for the customer's event   | 0.0 or 1.0 flag value   |
| complained_email_evidence |  The flag to indicate if there is at least one Exponea campaign event of *'complained', 'preblocked', or 'unsubscribed'* types registered for the customer's event   | 0.0 or 1.0 flag value   |
| reacted_email_evidence |  The flag to indicate if there is at least one Exponea campaign event of *'clicked' or 'opened'* types registered for the customer's event      | 0.0 or 1.0 flag value   |
| cum_no_book |  The cumulative number of bookings made by this customer before this appointment (for this specific car)                 | Arbitrary int value     |
| lead_price  |  The quote price offered to a lead (in local currency)                 | Arbitrary float value   |
| day_appointment_quote | Day diff from the date the lead created in CRM and the planned appointment date        | Arbitrary float value   |
| day_appointment_created | Day diff between the appointment created date and the actual date of the appointment scheduled       | Arbitrary float value   |
| num_of_doors | The number of doors in a car               | Arbitrary float value   |
| add_model    | Additional model description | Arbitrary string value  |
| air_con      | Flag to indicate if a car has an air conditioning unit. Extracted from the car trim in preprocessing  | 0/1 int flag value      |
| cd_player    | Flag to indicate if a car has a CD player unit. Extracted from the car trim in preprocessing | 0/1 int flag value      | 
| gps          | Flag to indicate if a car has a GPS unit. Extracted from the car trim in preprocessing | 0/1 int flag value      |

## ML Model Output

The model output is expected to be as follows

```
prediction_data = {
    'conversion_probability': proba,
    'profitability': not_implemented_placeholder,
    'expected_gross_profit': not_implemented_placeholder,
    'expected_revenue': not_implemented_placeholder,
}

final_output = {
    'retail_inspection': prediction_data
}
```

*Note:* The implementation for *'profitability', 'expected_gross_profit', and 'expected_revenue'* shall be the same as implemented in Quote-to-Booking Conversion prediction model. Please consult Akash Gupta (akash.gupta1@abc.com) for the relevant details.

# Final Versions of the Relevant Notebooks

Below are the references to the final versions of the Collab notebooks used to engineer the pipelines as well the training/validation for the online Booking (Appointment)-to-Inspection conversion (show-up) forecasting model for Mexico (MX).

- Data Reader: https://colab.research.google.com/drive/1JAApn32D6i7lhBvpTHRDhHS9enbKNMdc#scrollTo=9FDb5kZ-RsU2 
- Data Preprocessing : https://colab.research.google.com/drive/1LhcDz013OO6BVpqedEreB1CR5kgWfGSj#scrollTo=3syoOmJyEgyX
- ML Modelling: https://colab.research.google.com/drive/1HFPSkE1q7MeVWIOhf7gkNWjV91RymgIL#scrollTo=ZA6ck_1zBecg

*Notes:* 

- In the ML Modelling notebook, it has been ended up with the CatBoost-based model to go live
- The offline versions of the above-mentioned notebooks (as of Mar 30, 2021) have been also uploaded to the repo (see them under `./notebooks/final/`)

# TODO List

It would be nice to implement the data extraction, preprocessing, and model training/testing capabilities into the wrapper codebase, to facilitate the seamless model re-training at a later stage.

*Note:* You can refer to the respective notebooks listed in *'Final Versions of the Relevant Notebooks'* section above where such a logic has been already implemented.

# References

The main project page in Confluence can be navigated to via https://abccargroup.atlassian.net/wiki/spaces/IO/pages/2074247185/Scoring+of+seller+leads+Leadscoring 
