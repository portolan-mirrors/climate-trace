# Waste (Climate TRACE v5.10.0): agent guide

Claims here are quoted from Climate TRACE's data guide and data schema (the `about-the-data` and `data-schema` assets) or checked by the query beside them. The traps every sector shares (filter on `gas`, no `iso3_country`, negative and NULL values) are in the [catalog AGENTS.md](../AGENTS.md).

## Files

- `https://data.source.coop/portolan-mirrors/climate-trace/waste/<subsector>/<subsector>.parquet` for `domestic-wastewater-treatment-and-discharge`, `industrial-wastewater-treatment-and-discharge`, `solid-waste-disposal`. One schema across them, so a list reads as one table.
- `https://data.source.coop/portolan-mirrors/climate-trace/waste/waste-sources.parquet`: one row per `source_id`, totals for `summary_year` (2025 here).
- `https://data.source.coop/portolan-mirrors/climate-trace/waste/items.parquet`: the items as stac-geoparquet.

<!-- claim: SELECT source_id, start_time, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/domestic-wastewater-treatment-and-discharge/domestic-wastewater-treatment-and-discharge.parquet') GROUP BY ALL HAVING count(*) <> count(DISTINCT gas) LIMIT 5 -->
Rows per gas and the time span of `domestic-wastewater-treatment-and-discharge`; the key is `(source_id, start_time, gas)`:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT gas, count(*) AS rows, count(DISTINCT source_id) AS sources, min(start_time), max(end_time)
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/domestic-wastewater-treatment-and-discharge/domestic-wastewater-treatment-and-discharge.parquet')
GROUP BY gas ORDER BY gas;
```

## How each subsector locates its sources

- Points of individual sources: `domestic-wastewater-treatment-and-discharge`, `industrial-wastewater-treatment-and-discharge`, `solid-waste-disposal`.
- GADM 4.1 areas (`geometry_ref` = `gadm_<GID>`, `geometry` the centroid, `source_name` NULL because the names are GADM's): `domestic-wastewater-treatment-and-discharge`. This mirror has no GADM polygons (GADM licence).
<!-- claim: SELECT source_id FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/domestic-wastewater-treatment-and-discharge/domestic-wastewater-treatment-and-discharge.parquet') WHERE geometry_ref LIKE 'gadm%' AND source_name IS NOT NULL LIMIT 5 -->
- A source without coordinates has a NULL `geometry` (and NULL `bbox` members), so the tiles and any bounding-box filter leave it out. Count them (`geometry IS NULL`) before a spatial analysis:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/waste-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## What the subsector-specific fields mean

`other1` to `other10` are text. Each row's `other<n>_def` names its field; the names below are the ones this release's rows carry, with the data schema's unit where it names the same field. Cast after checking:

- `domestic-wastewater-treatment-and-discharge`: `other1` = dilution_factor (the data schema lists `other1` as "dillution_factor"); `other2` = population_served (population served); `other3` = population_equivalent (population_equiavlent); `other4` = Plant identification method.
- `industrial-wastewater-treatment-and-discharge`: `other1` = Plant identification method (‘hydrowaste’, ‘satellite_detected’, ‘government_reported’, ‘modeled’).
- `solid-waste-disposal`: `other1` = Metadata source; `other2` = Landfill area source; `other3` = Native waste id; `other4` = Emissions estimation method; `other5` = Last reported year; `other6` = Operating status; `other7` = Present landfill gas collection system; `other8` = Landfill cover type; `other9` = Original reported annual incoming waste (t of waste); `other10` = Original reported waste in place (t of waste).

## Recipes

Monthly co2e_100yr in 2025 of the ten biggest `domestic-wastewater-treatment-and-discharge` sources, joining the sources file to the subsector file on `source_id`:

```sql
INSTALL httpfs; LOAD httpfs;
WITH top AS (
  SELECT source_id
  FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/waste-sources.parquet')
  WHERE subsector = 'domestic-wastewater-treatment-and-discharge'
  ORDER BY co2e_100yr DESC NULLS LAST LIMIT 10)
SELECT e.source_id, e.start_time, e.emissions_quantity, e.confidence_emissions_quantity
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/domestic-wastewater-treatment-and-discharge/domestic-wastewater-treatment-and-discharge.parquet') e
JOIN top USING (source_id)
WHERE e.gas = 'co2e_100yr' AND year(e.start_time) = 2025
ORDER BY e.source_id, e.start_time;
```

Located sources inside a bounding box (Europe), so DuckDB skips row groups by the bbox column:

```sql
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
SELECT source_id, source_name, subsector, co2e_100yr, ST_AsText(geometry) AS wkt
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/waste-sources.parquet')
WHERE bbox.xmin >= -25 AND bbox.xmax <= 45 AND bbox.ymin >= 34 AND bbox.ymax <= 72
ORDER BY co2e_100yr DESC NULLS LAST LIMIT 20;
```
