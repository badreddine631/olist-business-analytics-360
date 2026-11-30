, days AS MATERIALIZED (
  SELECT DISTINCT buyer_id,purchase_on AS day FROM selected_orders WHERE status='delivered' AND buyer_id IS NOT NULL
), candidates AS (
  SELECT d.buyer_id,d.day,
         lag(day) OVER (PARTITION BY buyer_id ORDER BY day) AS previous_day
  FROM days d
), firsts AS (
  SELECT buyer_id,'baseline'::text AS variant,min(day) AS first_day FROM days GROUP BY buyer_id
  UNION ALL
  SELECT buyer_id,'washout_60d',min(day) FROM candidates
  WHERE day >= %(start)s::date + %(washout)s::int
    AND (previous_day IS NULL OR day-previous_day > %(washout)s::int)
  GROUP BY buyer_id
), assignment AS MATERIALIZED (
  SELECT buyer_id,variant,date_trunc('month',first_day)::date AS cohort,first_day FROM firsts
  UNION ALL
  SELECT buyer_id,'exclude_first_quarter',date_trunc('month',first_day)::date,first_day FROM firsts
  WHERE variant='baseline' AND date_trunc('month',first_day)>=%(start)s::date+make_interval(months=>%(early)s::int)
), sizes AS (
  SELECT variant,cohort,count(*) AS cohort_size FROM assignment GROUP BY 1,2
), monthly_members AS (
  SELECT a.variant,a.cohort,date_trunc('month',d.day)::date AS active_month,count(DISTINCT a.buyer_id) AS active
  FROM assignment a JOIN days d ON a.buyer_id=d.buyer_id AND d.day>=a.first_day
  GROUP BY 1,2,3
)
SELECT s.variant,s.cohort,k AS month_age,
       (s.cohort+make_interval(months=>k))::date AS active_month,s.cohort_size,
       coalesce(m.comparison_ready,false)
       AND (s.cohort+make_interval(months=>k+1))<=%(end)s::date AS eligible,
       coalesce(a.active,0) AS observed
FROM sizes s CROSS JOIN generate_series(0,%(max_age)s::int) AS g(k)
LEFT JOIN mart.coverage_month m ON m.series='purchase' AND m.month_start=(s.cohort+make_interval(months=>k))::date
LEFT JOIN monthly_members a ON (s.variant,s.cohort,(s.cohort+make_interval(months=>k))::date)=(a.variant,a.cohort,a.active_month)
ORDER BY 1,2,3
