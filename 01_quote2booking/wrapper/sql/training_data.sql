WITH
  session_end_temp AS (
  SELECT
    se.internal_customer_id AS original_id,
    coalesce(cih.internal_customer_id,
      se.internal_customer_id) AS latest_id,
    datetime_TRUNC(EXTRACT(DATETIME
      FROM
        se.timestamp AT TIME ZONE "America/Mexico_City"),
      second) AS end_time,
    se.properties.country,
    se.properties.duration AS raw_duration,
    CAST(ROUND(se.properties.duration *1000000) AS int64) AS duration,
    se.properties.utm_campaign,
    se.properties.city,
    se.properties.latitude,
    se.properties.longitude,
    se.properties.source,
    se.properties.browser,
    se.properties.location,
    se.properties.state,
    se.properties.device
  FROM
    `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.session_end` AS se
  LEFT JOIN
    `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.customers_id_history` AS cih
  ON
    cih.past_id = se.internal_customer_id
  WHERE
    EXTRACT(DATETIME
    FROM
      se.timestamp AT TIME ZONE "America/Mexico_City") >= '{{params.start_ts}}'
    AND
     EXTRACT(DATETIME
    FROM
      se.timestamp AT TIME ZONE "America/Mexico_City") <= '{{params.end_ts}}'),
  session_end AS(
  SELECT
    *,
    datetime_sub(end_time,
      INTERVAL duration microsecond) AS session_start
  FROM
    session_end_temp),
  quotes AS (
  SELECT
    internal_customer_id,
    properties.quote_price__75389689 as quote_price,
    properties.quote_utmcampaign__2dab2fda as quote_utmcampaign,
    properties.os,
    properties.quote_utmcontent__bfb2f095 as quote_utmcontent,
    properties.quote_utmsource__d26fdc09 as quote_utmsource,
    properties.quote_priceformatted__c4460fbf as quote_offer_price,
    properties.locale,
    properties.quote_phone,
    properties.runningexperiments__44a1e868 as experiment,
    properties.quote_year,
    properties.quote_trim,
    properties.quote_email,
    properties.browser as quote_browser,
    properties.location as quote_location,
    properties.quote_mileage,
    properties.quote_model,
    properties.quote_utmmedium__87f7797d as quote_utmmedium,
    properties.quote_dataprivacyconsentaddedon__dc5289f6 as dataprivacyconsentaddedon,
    properties.device as quote_device,
    properties.quote_make,
    properties.quote_pricemin__33cf4bbf as quote_min_price,
    properties.quote_pricemax__e235d783 as quote_max_price,
    properties.quote_utmcampaignid__cc2b2061 as quote_utmcampaign_id,
    properties.quote_utmadgroupid__9aad764d as quote_utm_ad_group_id,
    EXTRACT(DATETIME
    FROM
      timestamp AT TIME ZONE "America/Mexico_City") AS quote_time,
    datetime_TRUNC(EXTRACT(DATETIME
      FROM
        timestamp AT TIME ZONE "America/Mexico_City"),
      day) AS quote_day
  FROM
    `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.quote`
  WHERE
    EXTRACT(DATETIME
    FROM
      timestamp AT TIME ZONE "America/Mexico_City") >= '{{params.start_ts}}'),
  exponea_booked AS (
  SELECT
    internal_customer_id,
    properties.appointment_id AS booking_id,
    type AS booking_type,
    EXTRACT(DATETIME
    FROM
      timestamp AT TIME ZONE "America/Mexico_City") AS time_of_booking,
    properties.location_id,
    properties.location_branch,
    properties.appointment_date AS appointment_date,
    properties.lead_inspectiontype__c0c5d6ed AS inspection_type,
    properties.lead_cancellationreason__472d67ad AS booking_cancellation_reason,
    properties.appointment_slot,
    properties.location_city
  FROM
    `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.booked`
  WHERE
    properties.appointment_id IS NOT NULL),
  latest_locations AS (
  SELECT
    ce1.internal_customer_id,
    ce1.id_value as lead_id,
    count(*) as location_event_count,
    MAX(location.timestamp) as latest_event_date,
    MIN(location.timestamp) as first_event_date,
  FROM `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.locationsubmitted__09ee0bfb` location
    INNER JOIN `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.customers_external_ids` ce1 
      on location.internal_customer_id = ce1.internal_customer_id and ce1.id_name = 'leadId'
    WHERE
      EXTRACT(DATETIME
        FROM
        location.timestamp AT TIME ZONE "America/Mexico_City") >= '{{params.start_ts}}'
   GROUP BY 1,2
  ),
  exponea_locations AS (
    SELECT
      l.internal_customer_id,    
      l.lead_id,
      l.location_event_count,
      EXTRACT(DATETIME FROM l.first_event_date AT TIME ZONE "America/Mexico_City") as first_event_date,
      EXTRACT(DATETIME FROM l.latest_event_date AT TIME ZONE "America/Mexico_City") as latest_event_date,
      location.properties.lat as location_lon,
      location.properties.lng as location_lat,
    FROM `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.locationsubmitted__09ee0bfb` location
    LEFT JOIN latest_locations l ON l.latest_event_date = location.timestamp
    WHERE
      EXTRACT(DATETIME
        FROM
        location.timestamp AT TIME ZONE "America/Mexico_City") >= '{{params.start_ts}}'
  )
SELECT
  session_end.*,
  quotes.*,
  el.location_event_count,
  el.first_event_date as first_location_event_date,
  el.latest_event_date as latest_location_event_date,
  el.location_lon,
  el.location_lat,
  b.booking_id,
  appointment_date,
  time_of_booking,
  datetime_diff(time_of_booking, quote_time, second) as time_from_quote_to_booking,
FROM
  session_end
LEFT JOIN
  quotes
ON
  quotes.internal_customer_id = session_end.original_id
  AND datetime_TRUNC(quotes.quote_time,
    day) = datetime_TRUNC(session_end.session_start,
    day)
LEFT JOIN
  exponea_booked b
ON
  session_end.original_id = b.internal_customer_id
  AND datetime_TRUNC(session_end.session_start,
    day) = datetime_TRUNC(b.time_of_booking,
    day)
LEFT JOIN
  exponea_locations el
  ON el.internal_customer_id = quotes.internal_customer_id
WHERE
  NOT REGEXP_CONTAINS(quote_email, r'(abccargroup)|(abc)|(test)|(@abc)|(prueba)')
  AND (quote_time >= session_start
    AND quote_time <= end_time
    OR quote_time IS NULL)
  AND (time_of_booking >= quote_time
    AND time_of_booking <= end_time
    OR time_of_booking IS NULL)