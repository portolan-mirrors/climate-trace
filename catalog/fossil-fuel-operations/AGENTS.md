# Fossil fuel operations (Climate TRACE v5.10.0): agent guide

Claims here are quoted from Climate TRACE's data guide and data schema (the `about-the-data` and `data-schema` assets) or checked by the query beside them. The traps every sector shares (filter on `gas`, no `iso3_country`, negative and NULL values) are in the [catalog AGENTS.md](../AGENTS.md).

## Files

- `https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/<subsector>/<subsector>.parquet` for `coal-mining`, `oil-and-gas-production`, `oil-and-gas-refining`, `oil-and-gas-transport`. One schema across them, so a list reads as one table.
- `https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/fossil-fuel-operations-sources.parquet`: one row per `source_id`, totals for `summary_year` (2025 here).
- `https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/items.parquet`: the items as stac-geoparquet.

<!-- claim: SELECT source_id, start_time, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/coal-mining/coal-mining.parquet') GROUP BY ALL HAVING count(*) <> count(DISTINCT gas) LIMIT 5 -->
Rows per gas and the time span of `coal-mining`; the key is `(source_id, start_time, gas)`:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT gas, count(*) AS rows, count(DISTINCT source_id) AS sources, min(start_time), max(end_time)
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/coal-mining/coal-mining.parquet')
GROUP BY gas ORDER BY gas;
```

## How each subsector locates its sources

- Points of individual sources: `coal-mining`, `oil-and-gas-production`, `oil-and-gas-refining`, `oil-and-gas-transport`.
- A source without coordinates has a NULL `geometry` (and NULL `bbox` members), so the tiles and any bounding-box filter leave it out. Count them (`geometry IS NULL`) before a spatial analysis:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/fossil-fuel-operations-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## What the subsector-specific fields mean

`other1` to `other10` are text. Each row's `other<n>_def` names its field; the names below are the ones this release's rows carry, with the data schema's unit where it names the same field. Cast after checking:

- `coal-mining`: `other1` = Coal Type; `other2` = Coal Grade; `other3` = Total Reserves (Proven and Probable) (Million tonnes); `other4` = Total Resource (Inferred, Indicated, Measured) (Million Tonnes); `other5` = Primary Consumer, Destination; `other6` = Coal Plant, Steel Plant, Terminal; `other7` = Mine Depth  (the data schema lists `other7` as "Mine Depth"); `other8` = Mine Size  (the data schema lists `other8` as "Mine Size"); `other9` = GEM Wiki Page (ENG); `other10` = Emissions from fuel combustion.
- `oil-and-gas-production`: `other1` = basin name; `other2` = emissions from combustion; `other3` = emissions from fugitive; `other4` = emissions from flaring; `other5` = emissions from venting; `other6` = emissions from land use.
- `oil-and-gas-refining`: `other3` = % combustion; `other4` = % fugitive and processing; `other5` = % flaring.
- `oil-and-gas-transport`: `other1` = basin polygon; `other2` = emissions from combustion; `other3` = emissions from fugitive; `other4` = emissions from flaring; `other5` = emissions from venting; `other6` = emissions from land use.

## Recipes

Monthly co2e_100yr in 2025 of the ten biggest `coal-mining` sources, joining the sources file to the subsector file on `source_id`:

```sql
INSTALL httpfs; LOAD httpfs;
WITH top AS (
  SELECT source_id
  FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/fossil-fuel-operations-sources.parquet')
  WHERE subsector = 'coal-mining'
  ORDER BY co2e_100yr DESC NULLS LAST LIMIT 10)
SELECT e.source_id, e.start_time, e.emissions_quantity, e.confidence_emissions_quantity
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/coal-mining/coal-mining.parquet') e
JOIN top USING (source_id)
WHERE e.gas = 'co2e_100yr' AND year(e.start_time) = 2025
ORDER BY e.source_id, e.start_time;
```

Located sources inside a bounding box (Europe), so DuckDB skips row groups by the bbox column:

```sql
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
SELECT source_id, source_name, subsector, co2e_100yr, ST_AsText(geometry) AS wkt
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/fossil-fuel-operations-sources.parquet')
WHERE bbox.xmin >= -25 AND bbox.xmax <= 45 AND bbox.ymin >= 34 AND bbox.ymax <= 72
ORDER BY co2e_100yr DESC NULLS LAST LIMIT 20;
```
