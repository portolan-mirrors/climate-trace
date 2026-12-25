# Agriculture (Climate TRACE v5.10.0): agent guide

Claims here are quoted from Climate TRACE's data guide and data schema (the `about-the-data` and `data-schema` assets) or checked by the query beside them. The traps every sector shares (filter on `gas`, no `iso3_country`, negative and NULL values) are in the [catalog AGENTS.md](../AGENTS.md).

## Files

- `https://data.source.coop/portolan-mirrors/climate-trace/agriculture/<subsector>/<subsector>.parquet` for `crop-residues`, `cropland-fires`, `enteric-fermentation-cattle-operation`, `enteric-fermentation-cattle-pasture`, `manure-applied-to-soils`, `manure-left-on-pasture-cattle`, `manure-management-cattle-operation`, `rice-cultivation`, `synthetic-fertilizer-application`. One schema across them, so a list reads as one table.
- `https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet`: one row per `source_id`, totals for `summary_year` (2025 here).
- `https://data.source.coop/portolan-mirrors/climate-trace/agriculture/items.parquet`: the items as stac-geoparquet.

<!-- claim: SELECT source_id, start_time, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-management-cattle-operation/manure-management-cattle-operation.parquet') GROUP BY ALL HAVING count(*) <> count(DISTINCT gas) LIMIT 5 -->
Rows per gas and the time span of `manure-management-cattle-operation`; the key is `(source_id, start_time, gas)`:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT gas, count(*) AS rows, count(DISTINCT source_id) AS sources, min(start_time), max(end_time)
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-management-cattle-operation/manure-management-cattle-operation.parquet')
GROUP BY gas ORDER BY gas;
```

## How each subsector locates its sources

- Points of individual sources: `enteric-fermentation-cattle-operation`, `manure-management-cattle-operation`.
- GADM 4.1 areas (`geometry_ref` = `gadm_<GID>`, `geometry` the centroid, `source_name` NULL because the names are GADM's): `crop-residues`, `cropland-fires`, `enteric-fermentation-cattle-pasture`, `manure-applied-to-soils`, `manure-left-on-pasture-cattle`, `rice-cultivation`, `synthetic-fertilizer-application`. This mirror has no GADM polygons (GADM licence).
<!-- claim: SELECT source_id FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/crop-residues/crop-residues.parquet') WHERE geometry_ref LIKE 'gadm%' AND source_name IS NOT NULL LIMIT 5 -->
- Urban areas (`geometry_ref` = `ghs-fua_<id>`), whose polygons are in [city-boundaries](../city-boundaries/AGENTS.md): `crop-residues`, `cropland-fires`, `enteric-fermentation-cattle-pasture`, `manure-applied-to-soils`, `manure-left-on-pasture-cattle`, `rice-cultivation`, `synthetic-fertilizer-application`.
- A source without coordinates has a NULL `geometry` (and NULL `bbox` members), so the tiles and any bounding-box filter leave it out. Count them (`geometry IS NULL`) before a spatial analysis:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## What the subsector-specific fields mean

`other1` to `other10` are text. Each row's `other<n>_def` names its field; the names below are the ones this release's rows carry, with the data schema's unit where it names the same field. Cast after checking:

- `crop-residues`: `other1` = Id: level 1 GADM; `other2` = Id: level 2 GADM; `other3` = Aggregation_type; `other8` = FUA_Area; `other9` = FUA_population_2015.
- `cropland-fires`: `other1` = Id: level 1 GADM; `other2` = Id: level 2 GADM; `other3` = Aggregation_type; `other8` = FUA_Area (square_km); `other9` = FUA_population_2015.
- `enteric-fermentation-cattle-operation`: `other1` = Estimated start year for when operation was active and generating emissions (Year); `other2` = Total head of cattle estimate approach (floor, ceiling, fill, lnr_model, and reported_capacity); `other3` = Approach to identify the cattle operation (“ct_syn_ai”: Climate TRACE and RAIC lab ai. ”earthindex”:Earth Index model approach); `other4` = Estimated facility size. If blank, no facility size provided (Hectares); `other5` = Capacity factor (0-1); `other6` = Death and loss factor (0-1); `other7` = Original IPCC enteric fermentation emissions factor (kg CH4 head-1 yr-1).
- `enteric-fermentation-cattle-pasture`: `other8` = FUA_Area (square_km); `other9` = FUA_population_2015.
- `manure-applied-to-soils`: `other1` = Id: level 1 GADM; `other2` = Id: level 2 GADM; `other3` = Aggregation_type; `other8` = FUA_Area; `other9` = FUA_population_2015.
- `manure-left-on-pasture-cattle`: `other1` = Id: level 1 GADM; `other2` = Id: level 2 GADM; `other3` = Aggregation_type.
- `manure-management-cattle-operation`: `other1` = Estimated start year for when operation was active and generating emissions (Year); `other2` = Total head of cattle estimate approach (floor, ceiling, fill, lnr_model, and reported_capacity); `other3` = Approach to identify the cattle operation (“ct_syn_ai”: Climate TRACE and RAIC lab ai. ”earthindex”:Earth Index model approach); `other4` = Annual average N excretion per head of species/category T in the country (kg N animal-1 yr-1); `other5` = EF3: Emission factor for direct N2O emissions from manure management system S in the country (kg N2O-N/kg N in manure management system S); `other6` = Percent of managed manure nitrogen for livestock category T that volatilises as NH3 and NOx in the manure management system (fraction); `other7` = EF4: Emission factor for N2O emissions from atmospheric deposition of nitrogen on soils and water surfaces (kg N2O–N (kg NH3–N + NOX–N volatilised)-1); `other8` = Percent of managed manure nitrogen losses for livestock category T due to runoff and leaching during solid and liquid storage of manure (Fraction); `other9` = EF5: Emission factor for N2O emissions from nitrogen leaching and runoff (kg N2O–N (kg N leaching/runoff) -1); `other10` = Manure management system(s) at operation and the number of systems identified. i.e. “{liquid_slurry:2}” indicates there are two liquid slurry manure management systems at that location (Manure management systems defined: ”liquid_slurry”, which includes “pond” and “unknown”; ”aerobic_treatment”; ”solid_storage”; ”anaerobic_digestor”;).
- `rice-cultivation`: `other1` = Id: level 1 GADM; `other2` = Id: level 2 GADM; `other3` = Aggregation_type; `other4` = Rice yield per year for a given area; `other8` = FUA_Area (square_km); `other9` = FUA_population_2015.
- `synthetic-fertilizer-application`: `other1` = Id: level 1 GADM; `other2` = Id: level 2 GADM; `other3` = Aggregation_type; `other4` = Direct Emissions          (the data schema lists `other4` as "Direct Emissions"); `other5` = Direct Emissions Factor (t of Direct N2O per kg of N fertilizer); `other7` = Indirect Emissions Factor (t of indirect N2O per kg of N Fertilizer); `other8` = FUA_Area (square_km); `other9` = FUA_population_2015.

## Recipes

Monthly co2e_100yr in 2025 of the ten biggest `manure-management-cattle-operation` sources, joining the sources file to the subsector file on `source_id`:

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

Located sources inside a bounding box (Europe), so DuckDB skips row groups by the bbox column:

```sql
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
SELECT source_id, source_name, subsector, co2e_100yr, ST_AsText(geometry) AS wkt
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet')
WHERE bbox.xmin >= -25 AND bbox.xmax <= 45 AND bbox.ymin >= 34 AND bbox.ymax <= 72
ORDER BY co2e_100yr DESC NULLS LAST LIMIT 20;
```
