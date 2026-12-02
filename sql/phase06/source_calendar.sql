SELECT series,month_start,records,observed_days,calendar_days,coverage_status
FROM mart.coverage_month
WHERE series IN ('lead_contact','deal_won') AND month_start>=%(start)s::date AND month_start<%(end)s::date
ORDER BY series,month_start
