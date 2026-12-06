SELECT i.internal_customer_id 
FROM `gcloudltds.abc_5d1417ae_9170_11e8_8dfb_0a580a206142_views.customers_external_ids`  i
WHERE 
i.id_name = 'cookie' AND
i.id_value = '{{params.customer_cookie}}'