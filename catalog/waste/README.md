# Waste: Climate TRACE emissions by source

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/waste/collection.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The waste sector of the [Climate TRACE](https://climatetrace.org) emissions inventory, release v5.10.0. Solid-waste disposal sites, domestic and industrial wastewater treatment plants. Climate TRACE models each source's emissions from satellite and other remote sensing, machine learning and public data. This collection converts its CSV sector package to GeoParquet and vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.

## Subsectors

One item per subsector, each with one GeoParquet file of every source, time step and gas, with the confidence levels joined on (row counts in `table:row_count`). What a source, its activity and its capacity are, as Climate TRACE's data schema (the `data-schema` asset) defines them for this release's downloads:

| Subsector | A source is | Located as | Activity | Capacity | Data |
|---|---|---|---|---|---|
| [domestic-wastewater-treatment-and-discharge](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/waste/domestic-wastewater-treatment-and-discharge/domestic-wastewater-treatment-and-discharge.json) | Wastewater Plant Name (`domestic-wastewater-treatment-plant`) | individual sources, GADM areas | Total population served (population served or population equivalent) | Total population served (population served or population equivalent) | [domestic-wastewater-treatment-and-discharge.parquet](https://data.source.coop/portolan-mirrors/climate-trace/waste/domestic-wastewater-treatment-and-discharge/domestic-wastewater-treatment-and-discharge.parquet) |
| [industrial-wastewater-treatment-and-discharge](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/waste/industrial-wastewater-treatment-and-discharge/industrial-wastewater-treatment-and-discharge.json) | Wastewater Plant Name (`industrial-wastewater-treatment-plant`) | individual sources | Total Product (Tonnes of Product) | Total Product (Tonnes of Product) | [industrial-wastewater-treatment-and-discharge.parquet](https://data.source.coop/portolan-mirrors/climate-trace/waste/industrial-wastewater-treatment-and-discharge/industrial-wastewater-treatment-and-discharge.parquet) |
| [solid-waste-disposal](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/waste/solid-waste-disposal/solid-waste-disposal.json) | Landfill Name (`waste-disposal-site`) | individual sources | estimated_biodegradable_waste_in_place (Tonnes of waste) | Landfill surface area (m2) | [solid-waste-disposal.parquet](https://data.source.coop/portolan-mirrors/climate-trace/waste/solid-waste-disposal/solid-waste-disposal.parquet) |

[`waste-sources.parquet`](https://data.source.coop/portolan-mirrors/climate-trace/waste/waste-sources.parquet) has one row per source of every subsector with its total of each gas over 2025, the latest calendar year in which this sector's co2e_100yr rows cover all twelve months (`climatetrace:summary_year`). The vector tiles [`waste.pmtiles`](https://data.source.coop/portolan-mirrors/climate-trace/waste/waste.pmtiles) (layer `sources`) draw its rows that have a location. Sources without coordinates, by subsector:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/waste-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## Fields that differ by subsector

The columns are the same in every sector ([column reference](../README.md#columns)); what `source_type`, `activity`, `capacity`, `emissions_factor` and `other1` to `other10` hold differs by subsector. `source_type`, `emissions_factor` and `capacity_factor` are quoted from the data schema; the names of the other fields are the ones this release's rows carry in `other<n>_def`, with the schema's unit where it names the same field and its own name quoted where it names another:

- **domestic-wastewater-treatment-and-discharge**: `source_type`: Centralized WWTP type; `emissions_factor`: N/A; `capacity_factor`: 1 (Unitless); `other1`: dilution_factor (the data schema lists `other1` as "dillution_factor"); `other2`: population_served (population served); `other3`: population_equivalent (population_equiavlent); `other4`: Plant identification method; time step: month.
- **industrial-wastewater-treatment-and-discharge**: `source_type`: Industry; `emissions_factor`: N/A; `capacity_factor`: 1 (Unitless); `other1`: Plant identification method (‘hydrowaste’, ‘satellite_detected’, ‘government_reported’, ‘modeled’); time step: month.
- **solid-waste-disposal**: `source_type`: Type of waste facility; `emissions_factor`: t of CO2 per t of waste; `capacity_factor`: biodegradable_waste_in_place and area ratio (Tonnes per m2 of waste); `other1`: Metadata source; `other2`: Landfill area source; `other3`: Native waste id; `other4`: Emissions estimation method; `other5`: Last reported year; `other6`: Operating status; `other7`: Present landfill gas collection system; `other8`: Landfill cover type; `other9`: Original reported annual incoming waste (t of waste); `other10`: Original reported waste in place (t of waste); time step: month.

Units, gases, the confidence levels and what Climate TRACE says about uncertainty are the same for every sector: see the [catalog README](../README.md#units-confidence-and-uncertainty). No subsector of this sector has an other field about uncertainty.

## Licence

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the Climate TRACE [terms](https://climatetrace.org/terms), with the fields every sector drops for licence reasons listed in the [catalog README](../README.md#licence-and-what-was-removed). In this sector that includes the GADM region names of `domestic-wastewater-treatment-and-discharge`, whose `source_name` is NULL.

Climate TRACE reproduces some source-level estimates in this sector from third parties, whose own terms allow redistribution with attribution, so the collection `license` is `other` with a link for each:

- [US EPA FLIGHT and LMOP (US public domain): some solid-waste-disposal sources](https://ghgdata.epa.gov/ghgp/main.do)
- [Canada GHGRP facility data, Open Government Licence - Canada: some solid-waste-disposal sources](https://open.canada.ca/en/open-government-licence-canada)
- [European Pollutant Release and Transfer Register (EEA): some solid-waste-disposal sources](https://www.eea.europa.eu/en/legal-notice)

> Climate TRACE (2026), Climate TRACE Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed]. Converted to GeoParquet by Portolan Mirrors (https://source.coop/portolan-mirrors/climate-trace).

## Quick start

The ten biggest emitters of 2025 in this sector (DuckDB):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/waste-sources.parquet')
ORDER BY co2e_100yr DESC NULLS LAST
LIMIT 10;
```

Yearly totals by gas for domestic-wastewater-treatment-and-discharge in the United States, with the months each year covers (a release's last year may be partial; fewer than 12 months means incomplete coverage):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT year(start_time) AS year, gas, count(DISTINCT month(start_time)) AS months,
       round(sum(emissions_quantity)) AS tonnes
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/waste/domestic-wastewater-treatment-and-discharge/domestic-wastewater-treatment-and-discharge.parquet')
WHERE ne_adm0_a3 = 'USA'
GROUP BY ALL
ORDER BY year, gas;
```

## Styles

Circles over the vector tiles; the browser shows no legend for circle layers, so the classes are in each description.

| Style | What it shows |
|---|---|
| [co2e-100yr](./styles/co2e-100yr.json) (default) | Each source coloured by its 2025 total of co2e_100yr (t CO2e), light to dark at 500 t, 2 kt, 10 kt, 20 kt, 100 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_100yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2e-20yr](./styles/co2e-20yr.json) | Each source coloured by its 2025 total of co2e_20yr (t CO2e), light to dark at 500 t, 2 kt, 20 kt, 100 kt, 500 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_20yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [ch4](./styles/ch4.json) | Each source coloured by its 2025 total of ch4 (t), light to dark at 2 t, 20 t, 100 t, 1 kt, 5 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no ch4 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [n2o](./styles/n2o.json) | Each source coloured by its 2025 total of n2o (t), light to dark at 1 t, 2 t, 10 t, 50 t, 200 t (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no n2o row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [confidence](./styles/confidence.json) | Each source coloured by Climate TRACE's confidence in its co2e_100yr emissions (the most frequent level over 2025): high, medium, low, very low, from green to red. Grey: no level reported. |
| [subsector](./styles/subsector.json) | Each source coloured by its Climate TRACE subsector: domestic-wastewater-treatment-and-discharge, industrial-wastewater-treatment-and-discharge, solid-waste-disposal. |

## Provenance

Converted from `waste.zip` of release v5.10.0, one package per gas at `https://downloads.climatetrace.org/v5.10.0/sector_packages/<gas>/waste.zip` (the `source-*` assets, with size and checksum). No value is changed; the conversion is described in the [catalog README](../README.md#provenance) and done by [`tools/build.py`](https://github.com/portolan-mirrors/climate-trace/blob/main/tools/build.py). Methodology per subsector: [Climate TRACE methodology documents](https://github.com/climatetracecoalition/methodology-documents).
