# Forestry and land use: Climate TRACE emissions by source

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/collection.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The forestry and land use sector of the [Climate TRACE](https://climatetrace.org) emissions inventory, release v5.10.0. Forest clearing, degradation and fires, net forest, shrubland, wetland and soil-carbon change, removals and water reservoirs, mostly aggregated by administrative area. Climate TRACE models each source's emissions from satellite and other remote sensing, machine learning and public data. This collection converts its CSV sector package to GeoParquet and vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.

## Subsectors

One item per subsector, each with one GeoParquet file of every source, time step and gas, with the confidence levels joined on (row counts in `table:row_count`). What a source, its activity and its capacity are, as Climate TRACE's data schema (the `data-schema` asset) defines them for this release's downloads:

| Subsector | A source is | Located as | Activity | Capacity | Data |
|---|---|---|---|---|---|
| [forest-land-clearing](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forest-land-clearing/forest-land-clearing.json) | GADM or GHS-FUA (`cleared-area-gadm-0-1-2`) | GADM areas, urban areas | Total carbon stock deforested (t CO2) | Total annual carbon density in forested areas per ha (t CO2 / ha) | [forest-land-clearing.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forest-land-clearing/forest-land-clearing.parquet) |
| [forest-land-degradation](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forest-land-degradation/forest-land-degradation.json) | GADM or GHS-FUA (`degraded-area-gadm-0-1-2`) | GADM areas, urban areas | Total carbon stock degraded (t CO2) | Total annual carbon density in forested areas per ha (t CO2 / ha) | [forest-land-degradation.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forest-land-degradation/forest-land-degradation.parquet) |
| [forest-land-fires](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forest-land-fires/forest-land-fires.json) | GADM or GHS-FUA (`forest-fire-area-gadm-0-1-2`) | GADM areas, urban areas | Total carbon stock burned (t CO2) | Total annual carbon density in forested areas per ha (t CO2 / ha) | [forest-land-fires.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forest-land-fires/forest-land-fires.parquet) |
| [net-forest-land](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/net-forest-land/net-forest-land.json) | GADM or GHS-FUA (`net-forest-area-gadm-0-1-2`) | GADM areas, urban areas | Total carbon stock gained/lossed (t CO2) | Total annual carbon density in forested areas per ha (t CO2 / ha) | [net-forest-land.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/net-forest-land/net-forest-land.parquet) |
| [net-shrubgrass](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/net-shrubgrass/net-shrubgrass.json) | GADM or GHS-FUA (`net-shrubgrass-gadm-0-1-2`) | GADM areas, urban areas | Total carbon stock gained/lossed (t CO2) | Total annual carbon density in shrubgrass areas per ha (t CO2 / ha) | [net-shrubgrass.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/net-shrubgrass/net-shrubgrass.parquet) |
| [net-soil-organic-carbon](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/net-soil-organic-carbon/net-soil-organic-carbon.json) | GADM or GHS-FUA (`net-soil-organic-carbon-gadm-0-1-2`) | GADM areas, urban areas | Total gain or loss of soil organic carbon in agricultural lands (tonnes CO2eq / ha) | harvest area (hectares) | [net-soil-organic-carbon.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/net-soil-organic-carbon/net-soil-organic-carbon.parquet) |
| [net-wetland](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/net-wetland/net-wetland.json) | GADM or GHS-FUA (`net-wetland-area-gadm-0-1-2`) | GADM areas, urban areas | Total carbon stock gained/lossed (t CO2) | Total annual carbon density in wetland areas per ha (t CO2 / ha) | [net-wetland.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/net-wetland/net-wetland.parquet) |
| [removals](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/removals/removals.json) | GADM or GHS-FUA (`removals-area-gadm-0-1-2`) | GADM areas, urban areas | Total carbon stock regenerated (t CO2) | Total annual carbon density per ha (t CO2 / ha) | [removals.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/removals/removals.parquet) |
| [shrubgrass-fires](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/shrubgrass-fires/shrubgrass-fires.json) | GADM or GHS-FUA (`shrubgrass-fires-area-gadm-0-1-2`) | GADM areas, urban areas | Total carbon stock burned (t CO2) | Total annual carbon density in shrubgrass areas per ha (t CO2 / ha) | [shrubgrass-fires.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/shrubgrass-fires/shrubgrass-fires.parquet) |
| [water-reservoirs](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/water-reservoirs/water-reservoirs.json) | reservoir_name (`water-reservoirs`) | individual sources | Reservoir surface area, adjusted using capacity_factor (m2) | Maximum surface area ever calculated for the reservoir (m2) | [water-reservoirs.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/water-reservoirs/water-reservoirs.parquet) |
| [wetland-fires](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/wetland-fires/wetland-fires.json) | GADM or GHS-FUA (`wetland-fires-area-gadm-0-1-2`) | GADM areas, urban areas | Total carbon stock burned (t CO2) | Total annual carbon density per ha (t C / ha) | [wetland-fires.parquet](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/wetland-fires/wetland-fires.parquet) |

[`forestry-and-land-use-sources.parquet`](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forestry-and-land-use-sources.parquet) has one row per source of every subsector with its total of each gas over 2025, the latest calendar year in which this sector's co2e_100yr rows cover all twelve months (`climatetrace:summary_year`). The vector tiles [`forestry-and-land-use.pmtiles`](https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forestry-and-land-use.pmtiles) (layer `sources`) draw its rows that have a location. Sources without coordinates, by subsector:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forestry-and-land-use-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## Fields that differ by subsector

The columns are the same in every sector ([column reference](../README.md#columns)); what `source_type`, `activity`, `capacity`, `emissions_factor` and `other1` to `other10` hold differs by subsector. `source_type`, `emissions_factor` and `capacity_factor` are quoted from the data schema; the names of the other fields are the ones this release's rows carry in `other<n>_def`, with the schema's unit where it names the same field and its own name quoted where it names another:

- **forest-land-clearing**: `emissions_factor`: Emission efficiency factor (unitless); `capacity_factor`: deforested area (ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **forest-land-degradation**: `emissions_factor`: Emission efficiency factor (unitless); `capacity_factor`: degraded area (ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **forest-land-fires**: `emissions_factor`: Emission efficiency factor (unitless); `capacity_factor`: burned area (ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **net-forest-land**: `emissions_factor`: Emission efficiency factor (unitless); `capacity_factor`: area net gain/loss (ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **net-shrubgrass**: `emissions_factor`: Emission efficiency factor (unitless); `capacity_factor`: area net gain/loss (ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **net-soil-organic-carbon**: `emissions_factor`: Conversion factor 44/12 (constant) is used to convert delta SOC into CO₂eq mass and is treated as the carbon-to-CO₂ emission factor; `capacity_factor`: Field not included; `other1`: Id: level 1 GADM (the data schema lists `other1` as "Percentage of the area tilled"); `other2`: Id: level 2 GADM (the data schema lists `other2` as "Percentage of the area not tilled"); `other3`: Aggregation_type; `other8`: FUA_Area; `other9`: FUA_population_2015; time step: month.
- **net-wetland**: `emissions_factor`: Emission efficiency factor (unitless); `capacity_factor`: area net gain/loss (ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **removals**: `emissions_factor`: Emission efficiency factor (unitless); `capacity_factor`: area regenerated (ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **shrubgrass-fires**: `emissions_factor`: Emission efficiency factor (unitless); `capacity_factor`: burned area (ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **water-reservoirs**: `source_type`: reservoir_use; `emissions_factor`: t of [gas] per m2; `capacity_factor`: Fraction of surface area that are relevant to emissions (fraction); `other1`: IPCC Reservoir Category (either ‘FLRF’ or ‘LCFL’); `other2`: Climate Zone; `other3`: satellite data quality (‘low’,’medium’,’high’); `other4`: All_reservoir_uses_Hydrolakes (reservoir_use); `other5`: Commissioning_year (YYYY); `other6`: Trophic_status (‘oligotrophic’,’eutrophic’,’mesotrophic’); `other7`: ice_covered (‘yes’,’no’); `other8`: decommissioning_year (YYYY); time step: month.
- **wetland-fires**: `emissions_factor`: Emission efficiency factor (unitless); `capacity_factor`: area changed (ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.

Units, gases, the confidence levels and what Climate TRACE says about uncertainty are the same for every sector: see the [catalog README](../README.md#units-confidence-and-uncertainty). No subsector of this sector has an other field about uncertainty.

## Licence

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the Climate TRACE [terms](https://climatetrace.org/terms), with the fields every sector drops for licence reasons listed in the [catalog README](../README.md#licence-and-what-was-removed). In this sector that includes the GADM region names of `forest-land-clearing`, `forest-land-degradation`, `forest-land-fires`, `net-forest-land`, `net-shrubgrass`, `net-soil-organic-carbon`, `net-wetland`, `removals`, `shrubgrass-fires`, `wetland-fires`, whose `source_name` is NULL.

> Climate TRACE (2026), Climate TRACE Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed]. Converted to GeoParquet by Portolan Mirrors (https://source.coop/portolan-mirrors/climate-trace).

## Quick start

The ten biggest emitters of 2025 in this sector (DuckDB):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/forestry-and-land-use-sources.parquet')
ORDER BY co2e_100yr DESC NULLS LAST
LIMIT 10;
```

Yearly totals by gas for water-reservoirs in the United States, with the months each year covers (a release's last year may be partial; fewer than 12 months means incomplete coverage):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT year(start_time) AS year, gas, count(DISTINCT month(start_time)) AS months,
       round(sum(emissions_quantity)) AS tonnes
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/water-reservoirs/water-reservoirs.parquet')
WHERE ne_adm0_a3 = 'USA'
GROUP BY ALL
ORDER BY year, gas;
```

## Styles

Circles over the vector tiles; the browser shows no legend for circle layers, so the classes are in each description.

| Style | What it shows |
|---|---|
| [co2e-100yr](./styles/co2e-100yr.json) (default) | Each source coloured by its 2025 total of co2e_100yr (t CO2e), light to dark at 5 kt, 20 kt, 100 kt, 500 kt, 2 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_100yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2e-20yr](./styles/co2e-20yr.json) | Each source coloured by its 2025 total of co2e_20yr (t CO2e), light to dark at 5 kt, 20 kt, 100 kt, 500 kt, 2 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_20yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2](./styles/co2.json) | Each source coloured by its 2025 total of co2 (t), light to dark at 5 kt, 20 kt, 100 kt, 500 kt, 2 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [ch4](./styles/ch4.json) | Each source coloured by its 2025 total of ch4 (t), light to dark at 20 t, 100 t, 500 t, 2 kt, 10 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no ch4 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [confidence](./styles/confidence.json) | Each source coloured by Climate TRACE's confidence in its co2e_100yr emissions (the most frequent level over 2025): medium, low, very low, from green to red. Grey: no level reported. |
| [subsector](./styles/subsector.json) | Each source coloured by its Climate TRACE subsector: forest-land-clearing, forest-land-degradation, forest-land-fires, net-forest-land, net-shrubgrass, net-soil-organic-carbon, net-wetland, removals, shrubgrass-fires, water-reservoirs, wetland-fires. |

## Provenance

Converted from `forestry_and_land_use.zip` of release v5.10.0, one package per gas at `https://downloads.climatetrace.org/v5.10.0/sector_packages/<gas>/forestry_and_land_use.zip` (the `source-*` assets, with size and checksum). No value is changed; the conversion is described in the [catalog README](../README.md#provenance) and done by [`tools/build.py`](https://github.com/portolan-mirrors/climate-trace/blob/main/tools/build.py). Methodology per subsector: [Climate TRACE methodology documents](https://github.com/climatetracecoalition/methodology-documents).
