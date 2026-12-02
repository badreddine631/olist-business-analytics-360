SELECT l.mql_id,l.first_contact_on,l.landing_page_id,l.origin,l.won_at,
       l.deal_timing_state,l.outcome_state,l.cycle_days,
       d.business_segment,d.lead_type,d.lead_behaviour_profile,d.business_type,d.has_company,d.has_gtin,
       d.sdr_id,d.sr_id,d.declared_revenue_state,d.seller_id_linked,
       (d.mql_id IS NOT NULL) AS has_deal
FROM mart.lead l LEFT JOIN core.deal d USING(mql_id)
WHERE (%(start)s::date IS NULL OR l.first_contact_on>=%(start)s)
  AND (%(end)s::date IS NULL OR l.first_contact_on<%(end)s)
  AND (%(origin)s::text IS NULL OR COALESCE(l.origin,'unknown')=%(origin)s)
  AND (%(landing)s::text IS NULL OR COALESCE(l.landing_page_id,'unknown')=%(landing)s)
ORDER BY l.mql_id COLLATE "C"
