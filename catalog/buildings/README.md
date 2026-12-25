# Buildings: Climate TRACE emissions by source

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/buildings/collection.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The buildings sector of the [Climate TRACE](https://climatetrace.org) emissions inventory, release v5.10.0. Residential and non-residential onsite fuel use, aggregated by administrative area and city. Climate TRACE models each source's emissions from satellite and other remote sensing, machine learning and public data. This collection converts its CSV sector package to GeoParquet and vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.

## Subsectors

One item per subsector, each with one GeoParquet file of every source, time step and gas, with the confidence levels joined on (row counts in `table:row_count`). What a source, its activity and its capacity are, as Climate TRACE's data schema (the `data-schema` asset) defines them for this release's downloads:

| Subsector | A source is | Located as | Activity | Capacity | Data |
|---|---|---|---|---|---|
| [non-residential-onsite-fuel-usage](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/buildings/non-residential-onsite-fuel-usage/non-residential-onsite-fuel-usage.json) | GADM or GHS-FUA (`buildings-fuel-usage-gadm-0-1-2`) | GADM areas, urban areas | Total energy consumption in area (MJ) | Building area (m^2) | [non-residential-onsite-fuel-usage.parquet](https://data.source.coop/portolan-mirrors/climate-trace/buildings/non-residential-onsite-fuel-usage/non-residential-onsite-fuel-usage.parquet) |
| [residential-onsite-fuel-usage](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/buildings/residential-onsite-fuel-usage/residential-onsite-fuel-usage.json) | GADM or GHS-FUA (`buildings-fuel-usage-gadm-0-1-2`) | GADM areas, urban areas | Total energy consumption in area (MJ) | Building area (m^2) | [residential-onsite-fuel-usage.parquet](https://data.source.coop/portolan-mirrors/climate-trace/buildings/residential-onsite-fuel-usage/residential-onsite-fuel-usage.parquet) |

[`buildings-sources.parquet`](https://data.source.coop/portolan-mirrors/climate-trace/buildings/buildings-sources.parquet) has one row per source of every subsector with its total of each gas over 2025, the latest calendar year in which this sector's co2e_100yr rows cover all twelve months (`climatetrace:summary_year`). The vector tiles [`buildings.pmtiles`](https://data.source.coop/portolan-mirrors/climate-trace/buildings/buildings.pmtiles) (layer `sources`) draw its rows that have a location. Sources without coordinates, by subsector:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/buildings/buildings-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## Fields that differ by subsector

The columns are the same in every sector ([column reference](../README.md#columns)); what `source_type`, `activity`, `capacity`, `emissions_factor` and `other1` to `other10` hold differs by subsector. `source_type`, `emissions_factor` and `capacity_factor` are quoted from the data schema; the names of the other fields are the ones this release's rows carry in `other<n>_def`, with the schema's unit where it names the same field and its own name quoted where it names another:

- **non-residential-onsite-fuel-usage**: `emissions_factor`: t of [gas] per MJ; `capacity_factor`: Average energy intensity in area (MJ / m^2); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other4`: Biomass_CO2_emission_factor (Tonnes of CO2 per MJ); `other5`: Biomass_CH4_emission_factor (Tonnes of CH4 per MJ); `other6`: Biomass_N2O_emission_factor (Tonnes of N2O per MJ); `other7`: Biomass CO2 emissions (Tonnes of CO2); `other8`: Biomass CH4 emissions (Tonnes of CH4); `other9`: Biomass N2O emissions (Tonnes of N2O); `other10`: FUA_Area (square_km); time step: month.
- **residential-onsite-fuel-usage**: `emissions_factor`: t of CO2 per MJ; `capacity_factor`: Average energy intensity in area (MJ / m^2); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other4`: Biomass_CO2_emission_factor (Tonnes of CO2 per MJ); `other5`: Biomass_CH4_emission_factor (Tonnes of CH4 per MJ); `other6`: Biomass_N2O_emission_factor (Tonnes of N2O per MJ); `other7`: Biomass CO2 emissions (Tonnes of CO2); `other8`: Biomass CH4 emissions (Tonnes of CH4); `other9`: Biomass N2O emissions (Tonnes of N2O); `other10`: FUA_Area (square_km); time step: month.

Units, gases, the confidence levels and what Climate TRACE says about uncertainty are the same for every sector: see the [catalog README](../README.md#units-confidence-and-uncertainty). No subsector of this sector has an other field about uncertainty.

## Licence

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the Climate TRACE [terms](https://climatetrace.org/terms), with the fields every sector drops for licence reasons listed in the [catalog README](../README.md#licence-and-what-was-removed). In this sector that includes the GADM region names of `non-residential-onsite-fuel-usage`, `residential-onsite-fuel-usage`, whose `source_name` is NULL.

> Climate TRACE (2026), Climate TRACE Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed]. Converted to GeoParquet by Portolan Mirrors (https://source.coop/portolan-mirrors/climate-trace).

## Quick start

The ten biggest emitters of 2025 in this sector (DuckDB):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/buildings/buildings-sources.parquet')
ORDER BY co2e_100yr DESC NULLS LAST
LIMIT 10;
```

Yearly totals by gas for residential-onsite-fuel-usage in the United States, with the months each year covers (a release's last year may be partial; fewer than 12 months means incomplete coverage):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT year(start_time) AS year, gas, count(DISTINCT month(start_time)) AS months,
       round(sum(emissions_quantity)) AS tonnes
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/buildings/residential-onsite-fuel-usage/residential-onsite-fuel-usage.parquet')
WHERE ne_adm0_a3 = 'USA'
GROUP BY ALL
ORDER BY year, gas;
```

## Styles

Circles over the vector tiles; the browser shows no legend for circle layers, so the classes are in each description.

| Style | What it shows |
|---|---|
| [co2e-100yr](./styles/co2e-100yr.json) (default) | Each source coloured by its 2025 total of co2e_100yr (t CO2e), light to dark at 2 kt, 20 kt, 50 kt, 200 kt, 1 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_100yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2e-20yr](./styles/co2e-20yr.json) | Each source coloured by its 2025 total of co2e_20yr (t CO2e), light to dark at 5 kt, 20 kt, 100 kt, 200 kt, 1 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_20yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2](./styles/co2.json) | Each source coloured by its 2025 total of co2 (t), light to dark at 2 kt, 10 kt, 50 kt, 200 kt, 1 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [ch4](./styles/ch4.json) | Each source coloured by its 2025 total of ch4 (t), light to dark at 5 t, 20 t, 200 t, 500 t, 2 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no ch4 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [n2o](./styles/n2o.json) | Each source coloured by its 2025 total of n2o (t), light to dark at 0.2 t, 2 t, 5 t, 20 t, 50 t (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no n2o row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [confidence](./styles/confidence.json) | Each source coloured by Climate TRACE's confidence in its co2e_100yr emissions (the most frequent level over 2025): low, very low, from green to red. Grey: no level reported. |
| [subsector](./styles/subsector.json) | Each source coloured by its Climate TRACE subsector: non-residential-onsite-fuel-usage, residential-onsite-fuel-usage. |

## Provenance

Converted from `buildings.zip` of release v5.10.0, one package per gas at `https://downloads.climatetrace.org/v5.10.0/sector_packages/<gas>/buildings.zip` (the `source-*` assets, with size and checksum). No value is changed; the conversion is described in the [catalog README](../README.md#provenance) and done by [`tools/build.py`](https://github.com/portolan-mirrors/climate-trace/blob/main/tools/build.py). Methodology per subsector: [Climate TRACE methodology documents](https://github.com/climatetracecoalition/methodology-documents).
