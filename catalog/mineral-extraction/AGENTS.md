# Mineral extraction (Climate TRACE v5.10.0): agent guide

Claims here are quoted from Climate TRACE's data guide and data schema (the `about-the-data` and `data-schema` assets) or checked by the query beside them. The traps every sector shares (filter on `gas`, no `iso3_country`, negative and NULL values) are in the [catalog AGENTS.md](../AGENTS.md).

## Files

- `https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/<subsector>/<subsector>.parquet` for `bauxite-mining`, `copper-mining`, `iron-mining`. One schema across them, so a list reads as one table.
- `https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/mineral-extraction-sources.parquet`: one row per `source_id`, totals for `summary_year` (2025 here).
- `https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/items.parquet`: the items as stac-geoparquet.

<!-- claim: SELECT source_id, start_time, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/copper-mining/copper-mining.parquet') GROUP BY ALL HAVING count(*) <> count(DISTINCT gas) LIMIT 5 -->
Rows per gas and the time span of `copper-mining`; the key is `(source_id, start_time, gas)`:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT gas, count(*) AS rows, count(DISTINCT source_id) AS sources, min(start_time), max(end_time)
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/copper-mining/copper-mining.parquet')
GROUP BY gas ORDER BY gas;
```

## How each subsector locates its sources

- Points of individual sources: `bauxite-mining`, `copper-mining`, `iron-mining`.
- A source without coordinates has a NULL `geometry` (and NULL `bbox` members), so the tiles and any bounding-box filter leave it out. Count them (`geometry IS NULL`) before a spatial analysis:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/mineral-extraction-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## What the subsector-specific fields mean

`other1` to `other10` are text. Each row's `other<n>_def` names its field; the names below are the ones this release's rows carry, with the data schema's unit where it names the same field. Cast after checking:

- `bauxite-mining`: `other1` = Mine type (open pit, underground or both); `other2` = Mine status (Suspended', 'Closed', or 'Operating'); `other3` = Other minerals mined at this asset (Mineral type).
- `copper-mining`: `other1` = Mine type (open pit, underground or both); `other2` = Mine status (Suspended', 'Closed', or 'Operating'); `other3` = Other minerals mined at this asset (Mineral type).
- `iron-mining`: `other1` = Mine type (open pit, underground or both); `other2` = Mine status (Suspended', 'Closed', or 'Operating'); `other3` = Other minerals mined at this asset (Mineral type).

## Recipes

Monthly co2e_100yr in 2025 of the ten biggest `copper-mining` sources, joining the sources file to the subsector file on `source_id`:

```sql
INSTALL httpfs; LOAD httpfs;
WITH top AS (
  SELECT source_id
  FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/mineral-extraction-sources.parquet')
  WHERE subsector = 'copper-mining'
  ORDER BY co2e_100yr DESC NULLS LAST LIMIT 10)
SELECT e.source_id, e.start_time, e.emissions_quantity, e.confidence_emissions_quantity
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/copper-mining/copper-mining.parquet') e
JOIN top USING (source_id)
WHERE e.gas = 'co2e_100yr' AND year(e.start_time) = 2025
ORDER BY e.source_id, e.start_time;
```

Located sources inside a bounding box (Europe), so DuckDB skips row groups by the bbox column:

```sql
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
SELECT source_id, source_name, subsector, co2e_100yr, ST_AsText(geometry) AS wkt
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/mineral-extraction-sources.parquet')
WHERE bbox.xmin >= -25 AND bbox.xmax <= 45 AND bbox.ymin >= 34 AND bbox.ymax <= 72
ORDER BY co2e_100yr DESC NULLS LAST LIMIT 20;
```
