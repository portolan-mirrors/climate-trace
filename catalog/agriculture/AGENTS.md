# Agriculture (Climate TRACE v5.10.0): agent guide

Every claim here is quoted from Climate TRACE's data guide (the `about-the-data` asset) or measured from the data with the query beside it. Read the [README](./README.md) for the column table and the licence notes.

## Files

- Subsector files, one per item: `https://data.source.coop/portolan-mirrors/climate-trace/agriculture/<subsector>/<subsector>.parquet`, subsectors `crop-residues`, `cropland-fires`, `enteric-fermentation-cattle-operation`, `enteric-fermentation-cattle-pasture`, `manure-applied-to-soils`, `manure-left-on-pasture-cattle`, `manure-management-cattle-operation`, `rice-cultivation`, `synthetic-fertilizer-application`. All share one schema (`table:columns` on the collection), so a list of them reads as one table.
- `https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet`: one row per `source_id`, with totals for `summary_year` (2025 in this release).
- `items.parquet`: the items as stac-geoparquet, with each file's href, size and row count.
- S3 (no credentials): `s3://us-west-2.opendata.source.coop/portolan-mirrors/climate-trace/agriculture/...` with `SET s3_region = 'us-west-2'` and `SET s3_url_style = 'path'` in DuckDB.

## The table is long: filter on gas

Each source has one row per time step for each of `co2e_100yr`, `co2e_20yr`, `co2`, `ch4`, `n2o`. `co2e_100yr` and `co2e_20yr` already include the three single gases. Always filter `gas` before `sum(emissions_quantity)`; summing every row adds tonnes of different gases to tonnes of CO2-equivalent and counts every tonne of CO2 three times.

<!-- claim: SELECT source_id, start_time, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-management-cattle-operation/manure-management-cattle-operation.parquet') GROUP BY ALL HAVING count(*) <> count(DISTINCT gas) LIMIT 5 -->
The key of a row is `(source_id, start_time, gas)`:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT gas, count(*) AS rows, count(DISTINCT source_id) AS sources, min(start_time), max(end_time)
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-management-cattle-operation/manure-management-cattle-operation.parquet')
GROUP BY gas ORDER BY gas;
```

## Joins

- Subsector file to sources file: `source_id`.
- Item to file: the item id is the subsector name, and `subsector` holds it in both files.
- `geometry_ref` = `ghs-fua_<id>` joins to the [city-boundaries](../city-boundaries/AGENTS.md) collection for the urban-area polygon. `gadm_<GID>` names a GADM 4.1 area whose polygon this mirror does not carry (GADM licence); `geometry` holds its centroid.

```sql
INSTALL httpfs; LOAD httpfs;
SELECT s.subsector, count(*) AS sources, round(sum(s.co2e_100yr)) AS t_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet') s
GROUP BY 1 ORDER BY 3 DESC NULLS LAST;
```

## Quirks

- Geometry is a point, OGC:CRS84. For an aggregated source (a district, an urban area) it is the centroid of the area, per the data guide.
- Country: use `ne_adm0_a3` (Natural Earth, derived by this mirror). Climate TRACE's `iso3_country` is not in these files. A source in the open sea has no country.
- `source_name` is NULL for every source aggregated to a GADM area (subsectors `crop-residues`, `cropland-fires`, `enteric-fermentation-cattle-pasture`, `manure-applied-to-soils`, `manure-left-on-pasture-cattle`, `rice-cultivation`, `synthetic-fertilizer-application`): the names are GADM's and are not mirrored. Identify those sources by `source_id` or `geometry_ref`.
<!-- claim: SELECT source_id FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/crop-residues/crop-residues.parquet') WHERE geometry_ref LIKE 'gadm%' AND source_name IS NOT NULL LIMIT 5 -->
- `other1` to `other10` are text; cast them after you check `other<n>_def` for the subsector.
- `emissions_quantity` can be negative (net removals) and NULL (not yet estimated). The style breaks skip both; the biggest-emitter queries sort NULLs last but do not drop negative totals.
- The sources file sums `summary_year` only. For other years, aggregate the subsector files.
- A new Climate TRACE release can revise every past month. Compare releases by `version` on the collection, not by date.

## Recipes

Monthly co2e_100yr of the ten biggest sources in one subsector, from the sources file and the subsector file:

```sql
INSTALL httpfs; LOAD httpfs;
WITH top AS (
  SELECT source_id
  FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet')
  WHERE subsector = 'manure-management-cattle-operation'
  ORDER BY co2e_100yr DESC NULLS LAST LIMIT 10)
SELECT e.source_id, e.start_time, e.emissions_quantity, e.confidence_emissions_quantity
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-management-cattle-operation/manure-management-cattle-operation.parquet') e
JOIN top USING (source_id)
WHERE e.gas = 'co2e_100yr' AND year(e.start_time) = 2025
ORDER BY e.source_id, e.start_time;
```

Sources inside a bounding box (here Europe), using the bbox covering column so DuckDB skips row groups:

```sql
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
SELECT source_id, source_name, subsector, co2e_100yr, ST_AsText(geometry) AS wkt
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet')
WHERE bbox.xmin >= -25 AND bbox.xmax <= 45 AND bbox.ymin >= 34 AND bbox.ymax <= 72
ORDER BY co2e_100yr DESC NULLS LAST LIMIT 20;
```
