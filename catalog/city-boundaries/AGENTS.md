# City boundaries: agent guide

Every claim here is quoted from Climate TRACE's data guide or measured from the data with the query beside it.

- One file: `https://data.source.coop/portolan-mirrors/climate-trace/city-boundaries/city-boundaries.parquet`, one MultiPolygon per row, OGC:CRS84.
- Key: `geometry_ref`, unique, `ghs-fua_<id>`. It is the `geometry_ref` of every city-aggregated source in the sector collections.
<!-- claim: SELECT geometry_ref FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/city-boundaries/city-boundaries.parquet') GROUP BY 1 HAVING count(*) > 1 LIMIT 5 -->
- There is no country column: Climate TRACE's is GADM data. Derive one with a spatial join if you need it.

Which sectors and subsectors point at urban areas, and how many sources each holds, across every sector's sources file:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT regexp_extract(filename, '([a-z-]+)-sources\.parquet$', 1) AS sector, subsector, count(*) AS sources
FROM read_parquet([
  'https://data.source.coop/portolan-mirrors/climate-trace/power/power-sources.parquet',
  'https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet',
  'https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/fossil-fuel-operations-sources.parquet',
  'https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/mineral-extraction-sources.parquet',
  'https://data.source.coop/portolan-mirrors/climate-trace/transportation/transportation-sources.parquet',
  'https://data.source.coop/portolan-mirrors/climate-trace/buildings/buildings-sources.parquet',
  'https://data.source.coop/portolan-mirrors/climate-trace/waste/waste-sources.parquet',
  'https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet',
  'https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forestry-and-land-use-sources.parquet'
], filename = true, union_by_name = true)
WHERE geometry_ref LIKE 'ghs-fua%'
GROUP BY ALL ORDER BY 1, 2;
```
