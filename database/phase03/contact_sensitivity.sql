-- CO-02 exposes eligibility/censoring, not channel conversion conclusions.
WITH setup AS (SELECT rules FROM ops.parameters), scoped AS (
  SELECT l.*,h.days,c.variant,(s.rules->>'deal_observation_end')::date AS observation_end,
         l.first_contact_on+h.days AS window_end
  FROM mart.lead l CROSS JOIN setup s CROSS JOIN (VALUES(30),(60),(90)) h(days)
  CROSS JOIN LATERAL (VALUES
       ('principal',(s.rules->>'contact_comparable_start')::date),
       ('sensitivity_2017',(s.rules->>'contact_start')::date)) c(variant,first)
  WHERE l.first_contact_on>=c.first AND l.first_contact_on<(s.rules->>'contact_end')::date
)
SELECT variant,days AS horizon_days,min(observation_end) AS observation_end,count(*) AS observed_contacts,
       count(*) FILTER(WHERE window_end>observation_end) AS censored,
       count(*) FILTER(WHERE outcome_state='linked_invalid') AS known_invalid,
       count(*) FILTER(WHERE window_end<=observation_end AND outcome_state<>'linked_invalid') AS eligible,
       count(*) FILTER(WHERE window_end<=observation_end AND outcome_state='linked_valid'
                       AND won_at::date>=first_contact_on AND won_at::date<window_end) AS linked_within_window
FROM scoped GROUP BY variant,days ORDER BY variant,days;
