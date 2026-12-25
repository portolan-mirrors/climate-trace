# Transportation: Climate TRACE emissions by source

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/transportation/collection.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The transportation sector of the [Climate TRACE](https://climatetrace.org) emissions inventory, release v5.10.0. Domestic and international aviation by airport, domestic and international shipping by port, and road transport aggregated by administrative area and city. Climate TRACE models each source's emissions from satellite and other remote sensing, machine learning and public data. This collection converts its CSV sector package to GeoParquet and vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.

## Subsectors

One item per subsector, each with one GeoParquet file of every source, time step and gas, with the confidence levels joined on (row counts in `table:row_count`). What a source, its activity and its capacity are, as Climate TRACE's data schema (the `data-schema` asset) defines them for this release's downloads:

| Subsector | A source is | Located as | Activity | Capacity | Data |
|---|---|---|---|---|---|
| [domestic-aviation](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/transportation/domestic-aviation/domestic-aviation.json) | Airport Name (`domestic-airport`) | individual sources | Total fuel consumed (t of fuel) | Number of flights (flights) | [domestic-aviation.parquet](https://data.source.coop/portolan-mirrors/climate-trace/transportation/domestic-aviation/domestic-aviation.parquet) |
| [domestic-shipping](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/transportation/domestic-shipping/domestic-shipping.json) | Port Name (`domestic-port`) | individual sources | Total nautical miles recorded for the trips to or from this port (Nautical miles (nmi)) | Total number of voyages and stays recorded for the port (voyages and stays) | [domestic-shipping.parquet](https://data.source.coop/portolan-mirrors/climate-trace/transportation/domestic-shipping/domestic-shipping.parquet) |
| [international-aviation](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/transportation/international-aviation/international-aviation.json) | Airport Name (`international-airport`) | individual sources | Total fuel consumed (t of fuel) | Number of flights (flights) | [international-aviation.parquet](https://data.source.coop/portolan-mirrors/climate-trace/transportation/international-aviation/international-aviation.parquet) |
| [international-shipping](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/transportation/international-shipping/international-shipping.json) | `international-port` | individual sources | Total nautical miles recorded for the trips to or from this port (Nautical miles (nmi)) | Total number of voyages and stays recorded for the port (voyages and stays) | [international-shipping.parquet](https://data.source.coop/portolan-mirrors/climate-trace/transportation/international-shipping/international-shipping.parquet) |
| [road-transportation](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/transportation/road-transportation/road-transportation.json) | GADM or GHS-FUA (`roads-gadm-0-1-2`) | GADM areas, urban areas | Total Vehicle km traveled (Vehicle*km) | Total road length (km) | [road-transportation.parquet](https://data.source.coop/portolan-mirrors/climate-trace/transportation/road-transportation/road-transportation.parquet) |

[`transportation-sources.parquet`](https://data.source.coop/portolan-mirrors/climate-trace/transportation/transportation-sources.parquet) has one row per source of every subsector with its total of each gas over 2025, the latest calendar year in which this sector's co2e_100yr rows cover all twelve months (`climatetrace:summary_year`). The vector tiles [`transportation.pmtiles`](https://data.source.coop/portolan-mirrors/climate-trace/transportation/transportation.pmtiles) (layer `sources`) draw its rows that have a location. Sources without coordinates, by subsector:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/transportation/transportation-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## Fields that differ by subsector

The columns are the same in every sector ([column reference](../README.md#columns)); what `source_type`, `activity`, `capacity`, `emissions_factor` and `other1` to `other10` hold differs by subsector. `source_type`, `emissions_factor` and `capacity_factor` are quoted from the data schema; the names of the other fields are the ones this release's rows carry in `other<n>_def`, with the schema's unit where it names the same field and its own name quoted where it names another:

- **domestic-aviation**: `emissions_factor`: t of CO2 per t of fuel; `capacity_factor`: Fuel burnt per flight (t of fuel per flight); `other1`: lto_CO2_tonnes (t of CO2); `other2`: lto_NOx_tonnes (t of NO2); time step: month.
- **domestic-shipping**: `emissions_factor`: t of CO2 per Nautical Miles (nmi); `capacity_factor`: Ratio of (Total nautical miles recorded for the trips that happened on port / Total number of voyages and stays recorded for the port) (Nautical miles (nmi) per voyages and stays); `other1`: economic_zone; `other2`: CO2_emissions_factor; time step: month.
- **international-aviation**: `emissions_factor`: t of CO2 per t of fuel; `capacity_factor`: Fuel burnt per flight (t of fuel per flight); `other1`: lto_CO2_tonnes (t of CO2); `other2`: lto_NOx_tonnes (t of NO2); time step: month.
- **international-shipping**: `emissions_factor`: t of CO2 per Nautical Miles (nmi); `capacity_factor`: Ratio of (Total nautical miles recorded for the trips that happened on port / Total number of voyages and stays recorded for the port) (Nautical miles (nmi) per voyages and stays); `other1`: economic_zone; `other2`: CO2_emissions_factor; `other10`: ship dead weight; time step: month.
- **road-transportation**: `emissions_factor`: t of CO2 per (Vehicle * km); `capacity_factor`: Average road utilization (vehicles in a month); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other4`: PM2.5 from Brakewear (tonnes); `other5`: PM2.5 from Tirewear (tonnes); `other6`: PM2.5 from Other (tonnes); `other7`: total non-GHG HC (tonnes); `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.

Units, gases, the confidence levels and what Climate TRACE says about uncertainty are the same for every sector: see the [catalog README](../README.md#units-confidence-and-uncertainty). No subsector of this sector has an other field about uncertainty.

## Licence

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the Climate TRACE [terms](https://climatetrace.org/terms), with the fields every sector drops for licence reasons listed in the [catalog README](../README.md#licence-and-what-was-removed). In this sector that includes the GADM region names of `road-transportation`, whose `source_name` is NULL.

> Climate TRACE (2026), Climate TRACE Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed]. Converted to GeoParquet by Portolan Mirrors (https://source.coop/portolan-mirrors/climate-trace).

## Quick start

The ten biggest emitters of 2025 in this sector (DuckDB):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/transportation/transportation-sources.parquet')
ORDER BY co2e_100yr DESC NULLS LAST
LIMIT 10;
```

Yearly totals by gas for domestic-shipping in the United States, with the months each year covers (a release's last year may be partial; fewer than 12 months means incomplete coverage):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT year(start_time) AS year, gas, count(DISTINCT month(start_time)) AS months,
       round(sum(emissions_quantity)) AS tonnes
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/transportation/domestic-shipping/domestic-shipping.parquet')
WHERE ne_adm0_a3 = 'USA'
GROUP BY ALL
ORDER BY year, gas;
```

## Styles

Circles over the vector tiles; the browser shows no legend for circle layers, so the classes are in each description.

| Style | What it shows |
|---|---|
| [co2e-100yr](./styles/co2e-100yr.json) (default) | Each source coloured by its 2025 total of co2e_100yr (t CO2e), light to dark at 20 kt, 50 kt, 200 kt, 500 kt, 2 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_100yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2e-20yr](./styles/co2e-20yr.json) | Each source coloured by its 2025 total of co2e_20yr (t CO2e), light to dark at 20 kt, 50 kt, 200 kt, 500 kt, 2 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_20yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2](./styles/co2.json) | Each source coloured by its 2025 total of co2 (t), light to dark at 20 kt, 50 kt, 200 kt, 500 kt, 2 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [ch4](./styles/ch4.json) | Each source coloured by its 2025 total of ch4 (t), light to dark at 0.5 t, 2 t, 5 t, 20 t, 100 t (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no ch4 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [n2o](./styles/n2o.json) | Each source coloured by its 2025 total of n2o (t), light to dark at 0.5 t, 1 t, 5 t, 10 t, 50 t (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no n2o row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [confidence](./styles/confidence.json) | Each source coloured by Climate TRACE's confidence in its co2e_100yr emissions (the most frequent level over 2025): medium, low, very low, from green to red. Grey: no level reported. |
| [subsector](./styles/subsector.json) | Each source coloured by its Climate TRACE subsector: domestic-aviation, domestic-shipping, international-aviation, international-shipping, road-transportation. |

## Provenance

Converted from `transportation.zip` of release v5.10.0, one package per gas at `https://downloads.climatetrace.org/v5.10.0/sector_packages/<gas>/transportation.zip` (the `source-*` assets, with size and checksum). No value is changed; the conversion is described in the [catalog README](../README.md#provenance) and done by [`tools/build.py`](https://github.com/portolan-mirrors/climate-trace/blob/main/tools/build.py). Methodology per subsector: [Climate TRACE methodology documents](https://github.com/climatetracecoalition/methodology-documents).
