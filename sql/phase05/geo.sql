SELECT source_side,state_display,population,prefix_matched,usable_matched
FROM mart.geo_coverage
WHERE (%(side)s::text IS NULL OR source_side=%(side)s)
  AND (%(geo_uf)s::text IS NULL OR state_display=%(geo_uf)s)
ORDER BY 1,2
