# Manufacturing (Climate TRACE v5.10.0): agent guide

Claims here are quoted from Climate TRACE's data guide and data schema (the `about-the-data` and `data-schema` assets) or checked by the query beside them. The traps every sector shares (filter on `gas`, no `iso3_country`, negative and NULL values) are in the [catalog AGENTS.md](../AGENTS.md).

## Files

- `https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/<subsector>/<subsector>.parquet` for `aluminum`, `cement`, `chemicals`, `food-beverage-tobacco`, `glass`, `iron-and-steel`, `lime`, `other-chemicals`, `other-manufacturing`, `other-metals`, `petrochemical-steam-cracking`, `pulp-and-paper`, `textiles-leather-apparel`. One schema across them, so a list reads as one table.
- `https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet`: one row per `source_id`, totals for `summary_year` (2025 here).
- `https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/items.parquet`: the items as stac-geoparquet.

<!-- claim: SELECT source_id, start_time, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/food-beverage-tobacco/food-beverage-tobacco.parquet') GROUP BY ALL HAVING count(*) <> count(DISTINCT gas) LIMIT 5 -->
Rows per gas and the time span of `food-beverage-tobacco`; the key is `(source_id, start_time, gas)`:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT gas, count(*) AS rows, count(DISTINCT source_id) AS sources, min(start_time), max(end_time)
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/food-beverage-tobacco/food-beverage-tobacco.parquet')
GROUP BY gas ORDER BY gas;
```

## How each subsector locates its sources

- Points of individual sources: `aluminum`, `cement`, `chemicals`, `food-beverage-tobacco`, `glass`, `iron-and-steel`, `lime`, `other-chemicals`, `other-manufacturing`, `other-metals`, `petrochemical-steam-cracking`, `pulp-and-paper`, `textiles-leather-apparel`.
- A source without coordinates has a NULL `geometry` (and NULL `bbox` members), so the tiles and any bounding-box filter leave it out. Count them (`geometry IS NULL`) before a spatial analysis:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## What the subsector-specific fields mean

`other1` to `other10` are text. Each row's `other<n>_def` names its field; the names below are the ones this release's rows carry, with the data schema's unit where it names the same field. Cast after checking:

- `aluminum`: `other1` = total emissions factor. Aluminium: anode Consumption emissions + anode Production Emissions + Electrolysis Electricity Emissions. Alumina: Refining direct emissions + electricity use emissions (t of CO2 per t of aluminum/alumina); `other2` = total emissions (t of CO2); `other3` = electricity_use_factor (MWh per t of aluminum/alumina); `other4` = electricity_use (MWh); `other5` = grid_emissions_intensity (t of CO2 per MWH); `other6` = Percentage of emissions from smelting (percentage); `other7` = Percent of emissions from fuel combustion (percentage); `other8` = field_not_included; `other9` = field_not_included; `other10` = field_not_included.
- `cement`: `other1` = Direct and Indirect emissions factor: calcination, fuel use and electricity use (t of CO2 per t of Clinker); `other2` = Calcination emissions factor (the data schema lists `other2` as "Direct and Indirect emissions: calcination, fuel use and electricity use"); `other3` = Fuel emissions factor (t of CO2 per t Cement); `other4` = electricity_use_factor (MWh per t of cement); `other5` = electricity_use (MWh); `other6` = grid_emissions_intensity (t CO2 per MWH); `other7` = cement_type (‘OPC’, ‘OPC grey’, ‘OPC white’, ‘blended’, ‘blended grey’, ‘blended white’, ‘blast furnace slag’); `other8` = ers_technology (‘alternative_fuel’, ‘ccs_ccus’, ‘clay_calcination’ or any combination of the above); `other9` = clinker_to_cement_ratio (Unitless); `other10` = model_methodology (e.g satellite_monitored or extrapolation or disaggregation).
- `iron-and-steel`: `other1` = Direct and Indirect emissions factor: includes electricity use (t of CO2 per t of steel); `other2` = direct and indirect emissions (T of CO2); `other3` = electricity_use_factor (MWh per t of steel); `other4` = electricity_use (MWh); `other5` = grid_emissions_intensity (t CO2 per MWH); `other6` = model_methodology (e.g satellite_monitored or extrapolation or disaggregation); `other7` = percentage_of_scrap_metal_utilized (fraction); `other8` = Percentage of IPPU emissions (%); `other9` = field_not_included; `other10` = field_not_included.
- `other-chemicals`: `other1` = Original sector from reporting entity; `other2` = Data source; `other3` = Original asset ID from data source.
- `other-manufacturing`: `other1` = Original sector from reporting entity; `other2` = Data source; `other3` = Original asset ID from data source.
- `other-metals`: `other1` = Original sector from reporting entity; `other2` = Data source; `other3` = Original asset ID from data source.
- `petrochemical-steam-cracking`: `other1` = co-located petrochemical facility id; `other3` = % combustion; `other4` = % fugitive and processing; `other5` = % flaring.
- `pulp-and-paper`: `other1` = model_methodology (e.g satellite_monitored or extrapolation or disaggregation).

## Recipes

Monthly co2e_100yr in 2025 of the ten biggest `food-beverage-tobacco` sources, joining the sources file to the subsector file on `source_id`:

```sql
INSTALL httpfs; LOAD httpfs;
WITH top AS (
  SELECT source_id
  FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet')
  WHERE subsector = 'food-beverage-tobacco'
  ORDER BY co2e_100yr DESC NULLS LAST LIMIT 10)
SELECT e.source_id, e.start_time, e.emissions_quantity, e.confidence_emissions_quantity
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/food-beverage-tobacco/food-beverage-tobacco.parquet') e
JOIN top USING (source_id)
WHERE e.gas = 'co2e_100yr' AND year(e.start_time) = 2025
ORDER BY e.source_id, e.start_time;
```

Located sources inside a bounding box (Europe), so DuckDB skips row groups by the bbox column:

```sql
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
SELECT source_id, source_name, subsector, co2e_100yr, ST_AsText(geometry) AS wkt
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet')
WHERE bbox.xmin >= -25 AND bbox.xmax <= 45 AND bbox.ymin >= 34 AND bbox.ymax <= 72
ORDER BY co2e_100yr DESC NULLS LAST LIMIT 20;
```
