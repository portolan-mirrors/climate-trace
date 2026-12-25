# Manufacturing: Climate TRACE emissions by source

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/collection.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The manufacturing sector of the [Climate TRACE](https://climatetrace.org) emissions inventory, release v5.10.0. Steel, cement, aluminium, chemicals, petrochemicals, pulp and paper, glass, lime, food, textiles and other plants, partly as individual plants and partly aggregated by area. Climate TRACE models each source's emissions from satellite and other remote sensing, machine learning and public data. This collection converts its CSV sector package to GeoParquet and vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.

## Subsectors

One item per subsector, each with one GeoParquet file of every source, time step and gas, with the confidence levels joined on (row counts in `table:row_count`). What a source, its activity and its capacity are, as Climate TRACE's data schema (the `data-schema` asset) defines them for this release's downloads:

| Subsector | A source is | Located as | Activity | Capacity | Data |
|---|---|---|---|---|---|
| [aluminum](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/aluminum/aluminum.json) | Aluminum Smelter Plant Name or Country-gadm2 (`aluminum-plant`) | individual sources | Alumina or Aluminum production (t of alumina or aluminum) | Refinery or Smelter plant monthly capacity (t of alumina or aluminum) | [aluminum.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/aluminum/aluminum.parquet) |
| [cement](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/cement/cement.json) | Cement Plant Name (`cement-plant`) | individual sources | Cement production (t of cement) | Cement plant monthly capacity (t of cement) | [cement.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/cement/cement.parquet) |
| [chemicals](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/chemicals/chemicals.json) | Country-gadm2_chemical (`chemicals-plant`, `chemicals-gadm-0-1-2`) | individual sources | Chemical production (t of chemical) | Chemical plant monthly capacity (t of chemical) | [chemicals.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/chemicals/chemicals.parquet) |
| [food-beverage-tobacco](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/food-beverage-tobacco/food-beverage-tobacco.json) | N/A (`food-beverage-tobacco-plant`) | individual sources | Output (USD) | Output (USD) | [food-beverage-tobacco.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/food-beverage-tobacco/food-beverage-tobacco.parquet) |
| [glass](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/glass/glass.json) | Plant Name (`glass-plant`) | individual sources | Glass production (t of glass) | Glass output (USD) | [glass.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/glass/glass.parquet) |
| [iron-and-steel](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/iron-and-steel/iron-and-steel.json) | Steel Plant Name (`iron-and-steel-plant`) | individual sources | Steel production (t of steel) | Steel plant monthly capacity (t of steel) | [iron-and-steel.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/iron-and-steel/iron-and-steel.parquet) |
| [lime](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/lime/lime.json) | Plant Name (`lime-plant`) | individual sources | Lime production (t of lime) | Lime production (t of lime) | [lime.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/lime/lime.parquet) |
| [other-chemicals](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-chemicals/other-chemicals.json) | Plant Name (`other-chemicals-gadm-0-1-2`) | individual sources | 1 (Factories) | 1 (Factories) | [other-chemicals.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-chemicals/other-chemicals.parquet) |
| [other-manufacturing](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-manufacturing/other-manufacturing.json) | Plant Name (`other-manufacturing-plant`) | individual sources | Number of factories (factories) | Number of factories (factories) | [other-manufacturing.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-manufacturing/other-manufacturing.parquet) |
| [other-metals](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-metals/other-metals.json) | Plant Name (`other-metals-gadm-0-1-2`) | individual sources | 1 (Factories) | 1 (Factories) | [other-metals.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-metals/other-metals.parquet) |
| [petrochemical-steam-cracking](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/petrochemical-steam-cracking/petrochemical-steam-cracking.json) | Petrochemical Plant name (`petrochemical-steam-cracking-plant`) | individual sources | Total ethylene production (Tonnes) | Maximum ethylene production (t of ethylene) | [petrochemical-steam-cracking.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/petrochemical-steam-cracking/petrochemical-steam-cracking.parquet) |
| [pulp-and-paper](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/pulp-and-paper/pulp-and-paper.json) | Country-gadm2 (`pulp-and-paper-gadm-0-1-2`) | individual sources | Pulp and paper production (t of pulp & paper) | Pulp and paper plant monthly capacity (t of pulp & paper) | [pulp-and-paper.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/pulp-and-paper/pulp-and-paper.parquet) |
| [textiles-leather-apparel](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/textiles-leather-apparel/textiles-leather-apparel.json) | Facility Name (`textiles-leather-apparel-plant`) | individual sources | Output (USD) | Output (USD) | [textiles-leather-apparel.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/textiles-leather-apparel/textiles-leather-apparel.parquet) |

[`manufacturing-sources.parquet`](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet) has one row per source of every subsector with its total of each gas over 2025, the latest calendar year in which this sector's co2e_100yr rows cover all twelve months (`climatetrace:summary_year`). The vector tiles [`manufacturing.pmtiles`](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing.pmtiles) (layer `sources`) draw its rows that have a location. Sources without coordinates, by subsector:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## Fields that differ by subsector

The columns are the same in every sector ([column reference](../README.md#columns)); what `source_type`, `activity`, `capacity`, `emissions_factor` and `other1` to `other10` hold differs by subsector. `source_type`, `emissions_factor` and `capacity_factor` are quoted from the data schema; the names of the other fields are the ones this release's rows carry in `other<n>_def`, with the schema's unit where it names the same field and its own name quoted where it names another:

- **aluminum**: `source_type`: Refinery. smelting or integrated; `emissions_factor`: t of [gas] per t of alumina or aluminum (direct only); `capacity_factor`: capacity factor (unitless); `other1`: total emissions factor. Aluminium: anode Consumption emissions + anode Production Emissions + Electrolysis Electricity Emissions. Alumina: Refining direct emissions + electricity use emissions (t of CO2 per t of aluminum/alumina); `other2`: total emissions (t of CO2); `other3`: electricity_use_factor (MWh per t of aluminum/alumina); `other4`: electricity_use (MWh); `other5`: grid_emissions_intensity (t of CO2 per MWH); `other6`: Percentage of emissions from smelting (percentage); `other7`: Percent of emissions from fuel combustion (percentage); `other8`: field_not_included; `other9`: field_not_included; `other10`: field_not_included; time step: month.
- **cement**: `source_type`: Cement manufacturing method; `emissions_factor`: t of [gas] per t of cement (direct only); `capacity_factor`: capacity factor (unitless); `other1`: Direct and Indirect emissions factor: calcination, fuel use and electricity use (t of CO2 per t of Clinker); `other2`: Calcination emissions factor (the data schema lists `other2` as "Direct and Indirect emissions: calcination, fuel use and electricity use"); `other3`: Fuel emissions factor (t of CO2 per t Cement); `other4`: electricity_use_factor (MWh per t of cement); `other5`: electricity_use (MWh); `other6`: grid_emissions_intensity (t CO2 per MWH); `other7`: cement_type (‘OPC’, ‘OPC grey’, ‘OPC white’, ‘blended’, ‘blended grey’, ‘blended white’, ‘blast furnace slag’); `other8`: ers_technology (‘alternative_fuel’, ‘ccs_ccus’, ‘clay_calcination’ or any combination of the above); `other9`: clinker_to_cement_ratio (Unitless); `other10`: model_methodology (e.g satellite_monitored or extrapolation or disaggregation); time step: month.
- **chemicals**: `source_type`: Chemical manufactured (ammonia, methanol or soda ash); `emissions_factor`: t of [gas] per t of chemical (direct only); `capacity_factor`: capacity factor (unitless); time step: month.
- **food-beverage-tobacco**: `emissions_factor`: t of [gas] per USD; `capacity_factor`: 1 (unitless); time step: month.
- **glass**: `emissions_factor`: t of [gas] per USD; `capacity_factor`: 1 (unitless); time step: month.
- **iron-and-steel**: `source_type`: Steel manufacturing method; `emissions_factor`: t of [gas] per t of steel (direct only); `capacity_factor`: capacity factor (unitless); `other1`: Direct and Indirect emissions factor: includes electricity use (t of CO2 per t of steel); `other2`: direct and indirect emissions (T of CO2); `other3`: electricity_use_factor (MWh per t of steel); `other4`: electricity_use (MWh); `other5`: grid_emissions_intensity (t CO2 per MWH); `other6`: model_methodology (e.g satellite_monitored or extrapolation or disaggregation); `other7`: percentage_of_scrap_metal_utilized (fraction); `other8`: Percentage of IPPU emissions (%); `other9`: field_not_included; `other10`: field_not_included; time step: month.
- **lime**: `emissions_factor`: t of [gas] per t of lime; `capacity_factor`: 1 (unitless); time step: month.
- **other-chemicals**: `source_type`: Chemical type; `emissions_factor`: t of [gas] per factory; `capacity_factor`: 1 (unitless); `other1`: Original sector from reporting entity; `other2`: Data source; `other3`: Original asset ID from data source; time step: month.
- **other-manufacturing**: `source_type`: Product manufactured; `emissions_factor`: t of [gas] per factory; `capacity_factor`: 1 (unitless); `other1`: Original sector from reporting entity; `other2`: Data source; `other3`: Original asset ID from data source; time step: month.
- **other-metals**: `source_type`: metal type; `emissions_factor`: t of [gas] per factory; `capacity_factor`: 1 (unitless); `other1`: Original sector from reporting entity; `other2`: Data source; `other3`: Original asset ID from data source; time step: month.
- **petrochemical-steam-cracking**: `source_type`: Petrochemical plant feedstock; `emissions_factor`: t of [gas] per t of ethylene produced; `capacity_factor`: Utilization (unitless); `other1`: co-located petrochemical facility id; `other3`: % combustion; `other4`: % fugitive and processing; `other5`: % flaring; time step: month.
- **pulp-and-paper**: `source_type`: Pulp manufacturing type; `emissions_factor`: t of [gas] per t of Pulp & Paper (direct only); `capacity_factor`: capacity factor (unitless); `other1`: model_methodology (e.g satellite_monitored or extrapolation or disaggregation); time step: month.
- **textiles-leather-apparel**: `source_type`: factory type; `emissions_factor`: t of [gas] per USD; `capacity_factor`: 1 (unitless); time step: month.

Units, gases, the confidence levels and what Climate TRACE says about uncertainty are the same for every sector: see the [catalog README](../README.md#units-confidence-and-uncertainty). No subsector of this sector has an other field about uncertainty.

## Licence

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the Climate TRACE [terms](https://climatetrace.org/terms), with the fields every sector drops for licence reasons listed in the [catalog README](../README.md#licence-and-what-was-removed).

Climate TRACE reproduces some source-level estimates in this sector from third parties, whose own terms allow redistribution with attribution, so the collection `license` is `other` with a link for each:

- [European Pollutant Release and Transfer Register (EEA): some other-manufacturing sources](https://www.eea.europa.eu/en/legal-notice)
- [US EPA FLIGHT (US public domain): some other-manufacturing sources](https://ghgdata.epa.gov/ghgp/main.do)
- [Israel Pollutant Release and Transfer Register: some other-manufacturing sources](https://www.gov.il/en/departments/topics/prtr/govil-landing-page)

> Climate TRACE (2026), Climate TRACE Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed]. Converted to GeoParquet by Portolan Mirrors (https://source.coop/portolan-mirrors/climate-trace).

## Quick start

The ten biggest emitters of 2025 in this sector (DuckDB):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet')
ORDER BY co2e_100yr DESC NULLS LAST
LIMIT 10;
```

Yearly totals by gas for food-beverage-tobacco in the United States, with the months each year covers (a release's last year may be partial; fewer than 12 months means incomplete coverage):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT year(start_time) AS year, gas, count(DISTINCT month(start_time)) AS months,
       round(sum(emissions_quantity)) AS tonnes
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/food-beverage-tobacco/food-beverage-tobacco.parquet')
WHERE ne_adm0_a3 = 'USA'
GROUP BY ALL
ORDER BY year, gas;
```

## Styles

Circles over the vector tiles; the browser shows no legend for circle layers, so the classes are in each description.

| Style | What it shows |
|---|---|
| [co2e-100yr](./styles/co2e-100yr.json) (default) | Each source coloured by its 2025 total of co2e_100yr (t CO2e), light to dark at 2 kt, 20 kt, 200 kt, 1 Mt, 5 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_100yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2e-20yr](./styles/co2e-20yr.json) | Each source coloured by its 2025 total of co2e_20yr (t CO2e), light to dark at 2 kt, 20 kt, 200 kt, 1 Mt, 5 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_20yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2](./styles/co2.json) | Each source coloured by its 2025 total of co2 (t), light to dark at 2 kt, 20 kt, 200 kt, 1 Mt, 5 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [ch4](./styles/ch4.json) | Each source coloured by its 2025 total of ch4 (t), light to dark at 0.1 t, 1 t, 2 t, 10 t, 1 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no ch4 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [n2o](./styles/n2o.json) | Each source coloured by its 2025 total of n2o (t), light to dark at 0.02 t, 0.2 t, 2 t, 10 t (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no n2o row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [confidence](./styles/confidence.json) | Each source coloured by Climate TRACE's confidence in its co2e_100yr emissions (the most frequent level over 2025): medium, low, very low, from green to red. Grey: no level reported. |
| [subsector](./styles/subsector.json) | Each source coloured by its Climate TRACE subsector: aluminum, cement, chemicals, food-beverage-tobacco, glass, iron-and-steel, lime, other-chemicals, other-manufacturing, other-metals, petrochemical-steam-cracking, pulp-and-paper, textiles-leather-apparel. |

## Provenance

Converted from `manufacturing.zip` of release v5.10.0, one package per gas at `https://downloads.climatetrace.org/v5.10.0/sector_packages/<gas>/manufacturing.zip` (the `source-*` assets, with size and checksum). No value is changed; the conversion is described in the [catalog README](../README.md#provenance) and done by [`tools/build.py`](https://github.com/portolan-mirrors/climate-trace/blob/main/tools/build.py). Methodology per subsector: [Climate TRACE methodology documents](https://github.com/climatetracecoalition/methodology-documents).
