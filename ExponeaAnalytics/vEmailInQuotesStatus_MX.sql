CREATE OR REPLACE VIEW `abc-bi-prod.abcExponeaAnalytics.vEmailInQuotesStatus_MX`
AS
WITH quote_participants AS (
  SELECT DISTINCT
  q.internal_customer_id,
  q.properties.quote_email AS lead_email
  FROM `gcloudltds.abc_5d1417ae_9172_11fb_8dfb_0a580a206777_views.quote` q
),

invalid_emails AS (
  SELECT  
    c.internal_customer_id,
    count(*) as events_count
  FROM `gcloudltds.  FROM `gcloudltds.abc_5d1417ae_9172_11fb_8dfb_0a580a206777_views.quote` q
.campaign` c
  WHERE 
    c.properties.action_type = 'email'
    AND c.properties.status IN ('soft_bounced', 'dropped', 'hard_bounced', 'bounced')
  GROUP by 1
),
surpressed_emails AS (
  SELECT  
    c.internal_customer_id,
    count(*) as events_count
  FROM `gcloudltds.  FROM `gcloudltds.abc_5d1417ae_9172_11fb_8dfb_0a580a206777_views.quote` q
.campaign` c
  WHERE 
    c.properties.action_type = 'email'
    AND c.properties.status = 'suppressed'
  GROUP by 1
),
complained_emails AS (
  SELECT  
    c.internal_customer_id,
    count(*) as events_count
  FROM `gcloudltds.  FROM `gcloudltds.abc_5d1417ae_9172_11fb_8dfb_0a580a206777_views.quote` q
.campaign` c
  WHERE 
    c.properties.action_type = 'email'
    AND c.properties.status IN ('complained', 'preblocked', 'unsubscribed')
  GROUP by 1
),
reacted_emails AS (
  SELECT  
    c.internal_customer_id,
    count(*) as events_count
  FROM `gcloudltds.  FROM `gcloudltds.abc_5d1417ae_9172_11fb_8dfb_0a580a206777_views.quote` q
.campaign` c
  WHERE 
    c.properties.action_type = 'email'
    AND c.properties.status IN ('clicked', 'opened')
  GROUP by 1
)

SELECT
q.internal_customer_id,
q.lead_email AS lead_email,
im.events_count as invalid_email_evidence,
sm.events_count as surpressed_email_evidence,
cm.events_count as complained_email_evidence,
rm.events_count as reacted_email_evidence
FROM quote_participants q
LEFT JOIN invalid_emails im
  ON im.internal_customer_id = q.internal_customer_id
LEFT JOIN surpressed_emails sm
  ON sm.internal_customer_id = q.internal_customer_id
LEFT JOIN complained_emails cm
  ON cm.internal_customer_id = q.internal_customer_id
LEFT JOIN reacted_emails rm
  ON rm.internal_customer_id = q.internal_customer_id