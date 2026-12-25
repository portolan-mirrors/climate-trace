# Manufacturing: Climate TRACE emissions by source

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/collection.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The manufacturing sector of the [Climate TRACE](https://climatetrace.org) emissions inventory, release v5.10.0. Steel, cement, aluminium, chemicals, petrochemicals, pulp and paper, glass, lime, food, textiles and other plants, partly as individual plants and partly aggregated by area. Climate TRACE models each source's emissions from satellite and other remote sensing, machine learning and public data, and publishes them as CSV sector packages. This collection converts those packages to GeoParquet and vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.

## What is in it

One item per subsector. Each item has one GeoParquet file with one row per source, time step and gas, for every gas below, with the confidence levels joined on. The row counts are in `table:row_count` on each item and on the collection.

| Subsector | Located as | Data |
|---|---|---|
| [aluminum](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/aluminum/aluminum.json) | individual sources | [aluminum.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/aluminum/aluminum.parquet) |
| [cement](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/cement/cement.json) | individual sources | [cement.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/cement/cement.parquet) |
| [chemicals](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/chemicals/chemicals.json) | individual sources | [chemicals.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/chemicals/chemicals.parquet) |
| [food-beverage-tobacco](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/food-beverage-tobacco/food-beverage-tobacco.json) | individual sources | [food-beverage-tobacco.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/food-beverage-tobacco/food-beverage-tobacco.parquet) |
| [glass](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/glass/glass.json) | individual sources | [glass.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/glass/glass.parquet) |
| [iron-and-steel](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/iron-and-steel/iron-and-steel.json) | individual sources | [iron-and-steel.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/iron-and-steel/iron-and-steel.parquet) |
| [lime](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/lime/lime.json) | individual sources | [lime.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/lime/lime.parquet) |
| [other-chemicals](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-chemicals/other-chemicals.json) | individual sources | [other-chemicals.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-chemicals/other-chemicals.parquet) |
| [other-manufacturing](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-manufacturing/other-manufacturing.json) | individual sources | [other-manufacturing.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-manufacturing/other-manufacturing.parquet) |
| [other-metals](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-metals/other-metals.json) | individual sources | [other-metals.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/other-metals/other-metals.parquet) |
| [petrochemical-steam-cracking](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/petrochemical-steam-cracking/petrochemical-steam-cracking.json) | individual sources | [petrochemical-steam-cracking.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/petrochemical-steam-cracking/petrochemical-steam-cracking.parquet) |
| [pulp-and-paper](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/pulp-and-paper/pulp-and-paper.json) | individual sources | [pulp-and-paper.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/pulp-and-paper/pulp-and-paper.parquet) |
| [textiles-leather-apparel](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/textiles-leather-apparel/textiles-leather-apparel.json) | individual sources | [textiles-leather-apparel.parquet](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/textiles-leather-apparel/textiles-leather-apparel.parquet) |

The collection also has [`manufacturing-sources.parquet`](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet): one row per source of every subsector, with its total of each gas over 2025. That is the latest calendar year in which this sector's co2e_100yr rows cover all twelve months, recorded as `climatetrace:summary_year`. The vector tiles [`manufacturing.pmtiles`](https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing.pmtiles) are drawn from it (layer `sources`). A source Climate TRACE publishes without coordinates has a NULL `geometry` and is in neither the tiles nor a bounding-box query; count them with `SELECT count(*) FILTER (WHERE geometry IS NULL) FROM read_parquet('...-sources.parquet')`.

## Units, gases and confidence

- `emissions_quantity` is in metric tonnes of the gas named in `gas`: `co2e_100yr`, `co2e_20yr`, `co2`, `ch4`, `n2o`.
- `co2e_100yr` and `co2e_20yr` combine CO2, CH4 and N2O as CO2-equivalents with the IPCC Sixth Assessment Report (AR6) global warming potentials over 100 and 20 years. Their unit is tonnes of CO2-equivalent. Do not add them to the single-gas rows: that counts the same emissions twice.
- Each source has one row per time step per gas. Most subsectors report months; `temporal_granularity` says which, and `start_time` and `end_time` bound the step (UTC).
- A zero means the gas is not emitted; NULL means Climate TRACE has no estimate yet. A negative value is a net removal (for example forest regrowth).
- `confidence_*` columns are Climate TRACE's qualitative confidence in each value: very high, high, medium, low or very low. They come from the `_confidence` CSV of each subsector, joined on `source_id`, `start_time` and `gas`. `confidence_emissions_quantity` grades `emissions_quantity`.
- Climate TRACE publishes no numeric uncertainty (no error bars or ranges) in these files. No subsector of this sector has an other field about uncertainty.
- `activity`, `capacity` and `emissions_factor` carry their own unit columns. `emissions_factor` differs by gas.
- `other1` to `other10` hold extra fields whose meaning changes by subsector; `other1_def` to `other10_def` name them, and `climatetrace:other_fields` on each item lists the names.

## Licence and what was removed

Climate TRACE data is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with exceptions listed in the [terms](https://climatetrace.org/terms) and in the data guide (`about-the-data` asset). This mirror applies them as follows:

- `iso3_country` is dropped. Climate TRACE takes its country codes, names and boundaries from GADM 4.1, and the [GADM licence](https://gadm.org/license.html) does not allow redistribution. `ne_adm0_a3` and `ne_country` give the [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) country (public domain) of each source point instead.
- `source_name` is NULL for sources aggregated to a GADM area (`geometry_ref` starting with `gadm_`), because those names are GADM region names. `geometry_ref` itself is kept: it is the join key to Climate TRACE's own geometries download.
- The `_ownership` CSV files are not mirrored. They hold Global Energy Monitor ownership data, which the terms exclude from CC BY 4.0.
- The `_country_emissions` CSV files are not mirrored. They are keyed by the GADM country code, and several are reproduced from EDGAR, FAOSTAT or CEDS.
- Climate TRACE reproduces some source-level estimates in this sector directly from third parties, whose own terms allow redistribution with attribution. The collection `license` is therefore `other`, with a license link for each:
  - [European Pollutant Release and Transfer Register (EEA): some other-manufacturing sources](https://www.eea.europa.eu/en/legal-notice)
  - [US EPA FLIGHT (US public domain): some other-manufacturing sources](https://ghgdata.epa.gov/ghgp/)
  - [Israel Pollutant Release and Transfer Register: some other-manufacturing sources](https://www.gov.il/en/departments/topics/prtr/govil-landing-page)

Attribute Climate TRACE when you use the data, and say that this copy was converted:

> Climate TRACE (2026), Climate TRACE Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed]. Converted to GeoParquet by Portolan Mirrors (https://source.coop/portolan-mirrors/climate-trace).

## Quick start

The ten biggest emitters of 2025 in this sector, from the sources file (DuckDB):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/manufacturing/manufacturing-sources.parquet')
ORDER BY co2e_100yr DESC NULLS LAST
LIMIT 10;
```

Yearly totals by gas for food-beverage-tobacco, for the sources in the United States, with the number of months each year covers (the last year of a release is partial):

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

Each style draws the vector tiles as circles. The data browser derives a legend only from fill layers, so these styles show no legend; the classes are in each style's description.

| Style | What it shows |
|---|---|
| [co2e-100yr](./styles/co2e-100yr.json) (default) | Each source coloured by its 2025 total of co2e_100yr (t CO2e), light to dark at 2 kt, 20 kt, 200 kt, 1 Mt, 5 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_100yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2e-20yr](./styles/co2e-20yr.json) | Each source coloured by its 2025 total of co2e_20yr (t CO2e), light to dark at 2 kt, 20 kt, 200 kt, 1 Mt, 5 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_20yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2](./styles/co2.json) | Each source coloured by its 2025 total of co2 (t), light to dark at 2 kt, 20 kt, 200 kt, 1 Mt, 5 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [ch4](./styles/ch4.json) | Each source coloured by its 2025 total of ch4 (t), light to dark at 0.1 t, 1 t, 2 t, 10 t, 1 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no ch4 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [n2o](./styles/n2o.json) | Each source coloured by its 2025 total of n2o (t), light to dark at 0.02 t, 0.2 t, 2 t, 10 t (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no n2o row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [confidence](./styles/confidence.json) | Each source coloured by Climate TRACE's confidence in its co2e_100yr emissions (the most frequent level over 2025): medium, low, very low, from green to red. Grey: no level reported. |
| [subsector](./styles/subsector.json) | Each source coloured by its Climate TRACE subsector: aluminum, cement, chemicals, food-beverage-tobacco, glass, iron-and-steel, lime, other-chemicals, other-manufacturing, other-metals, petrochemical-steam-cracking, pulp-and-paper, textiles-leather-apparel. |

## Columns of the subsector files

| Column | Type | Meaning |
|---|---|---|
| `source_id` | int64 | The internal Climate TRACE identifier for each individual source of emissions. Every distinct emissions source is defined by a unique combination of facility name, country, source type, and subsector. |
| `source_type` | string | Description of the emission source classification. |
| `source_name` | string | Name of the entity or source that produced the emissions. Where exact names were not available, Climate TRACE has created descriptive names based on source location. NULL in this mirror where geometry_ref starts with gadm_: those names are GADM region names, which GADM's licence does not let us redistribute. |
| `subsector` | string | The more granular sector name for the emissions being measured (i.e. rice-cultivation, copper-mining, etc.) |
| `start_time` | timestamp | The time using Coordinated Universal Time (UTC) of emissions, either as an instance of start time of observation. |
| `end_time` | timestamp | The time using Coordinated Universal Time (UTC) of emissions, either as an instance of end time of observation. |
| `geometry_ref` | string | Corresponds to the reference id in the global geopackage at climatetrace.org/data. This id allows matching an aggregated emission source with its boundary geometry. gadm_* ids name GADM 4.1 areas, ghs-fua_* ids name GHSL functional urban areas (see the city-boundaries collection). |
| `gas` | string | The gas this row reports: co2e_100yr or co2e_20yr (CO2, CH4 and N2O combined as CO2-equivalents with IPCC AR6 global warming potentials over 100 or 20 years), co2, ch4 or n2o. Each source has one row per time step per gas. Filter on it before you sum emissions_quantity. |
| `emissions_quantity` | double | Quantity of gas emitted in metric tonnes. If reported quantity is zero, it means that gas is not emitted. If reported quantity is empty/null/N-A, data is not yet available. For co2e_* rows the unit is tonnes of CO2-equivalent. |
| `temporal_granularity` | string | Resolution of the data available (month or year). |
| `activity` | double | Activity of the entity producing the emissions, not including units. Activity data are not available for some subsectors due to licensing restrictions. |
| `activity_units` | string | Units of reported "activity". |
| `emissions_factor` | double | Emissions factor of reported activity. Emissions factors vary by sector, subsector, and source type. Differs by gas. |
| `emissions_factor_units` | string | Units of reported "emissions factor" field, for example "t of CO2e_100yr per MWh". |
| `capacity` | double | Capacity of the entity producing emissions, not including units. Because 'capacity' has different definitions in different sectors, see capacity_units. |
| `capacity_units` | string | Units of reported "capacity" field. |
| `capacity_factor` | double | Corresponds to the ratio of the actual source output (activity) to the source capacity. When data not available, this is not relevant for the subsector. |
| `other1` | string | Additional data field available for the subsector; other1_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other1_def` | string | Definition of reported data of the other1 field. |
| `other2` | string | Additional data field available for the subsector; other2_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other2_def` | string | Definition of reported data of the other2 field. |
| `other3` | string | Additional data field available for the subsector; other3_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other3_def` | string | Definition of reported data of the other3 field. |
| `other4` | string | Additional data field available for the subsector; other4_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other4_def` | string | Definition of reported data of the other4 field. |
| `other5` | string | Additional data field available for the subsector; other5_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other5_def` | string | Definition of reported data of the other5 field. |
| `other6` | string | Additional data field available for the subsector; other6_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other6_def` | string | Definition of reported data of the other6 field. |
| `other7` | string | Additional data field available for the subsector; other7_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other7_def` | string | Definition of reported data of the other7 field. |
| `other8` | string | Additional data field available for the subsector; other8_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other8_def` | string | Definition of reported data of the other8 field. |
| `other9` | string | Additional data field available for the subsector; other9_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other9_def` | string | Definition of reported data of the other9 field. |
| `other10` | string | Additional data field available for the subsector; other10_def names it. Text, because its meaning and type change by subsector. Empty or null: no additional data for the subsector. |
| `other10_def` | string | Definition of reported data of the other10 field. |
| `created_date` | timestamp | Date emissions source was added to the Climate TRACE database. |
| `modified_date` | timestamp | Last date on which any updates were made to the dataset for the specific source. |
| `confidence_source_type` | string | Confidence in the source_type classification. Qualitative confidence level: "very high", "high", "medium", "low" or "very low". From &lt;subsector&gt;_emissions_sources_confidence.csv, joined on source_id, start_time and gas. |
| `confidence_capacity` | string | Confidence in capacity. Qualitative confidence level: "very high", "high", "medium", "low" or "very low". From &lt;subsector&gt;_emissions_sources_confidence.csv, joined on source_id, start_time and gas. |
| `confidence_capacity_factor` | string | Confidence in capacity_factor. Qualitative confidence level: "very high", "high", "medium", "low" or "very low". From &lt;subsector&gt;_emissions_sources_confidence.csv, joined on source_id, start_time and gas. |
| `confidence_activity` | string | Confidence in activity. Qualitative confidence level: "very high", "high", "medium", "low" or "very low". From &lt;subsector&gt;_emissions_sources_confidence.csv, joined on source_id, start_time and gas. |
| `confidence_emissions_factor` | string | Confidence in this gas's emissions_factor. Qualitative confidence level: "very high", "high", "medium", "low" or "very low". From &lt;subsector&gt;_emissions_sources_confidence.csv, joined on source_id, start_time and gas. |
| `confidence_emissions_quantity` | string | Confidence in this gas's emissions_quantity. Qualitative confidence level: "very high", "high", "medium", "low" or "very low". From &lt;subsector&gt;_emissions_sources_confidence.csv, joined on source_id, start_time and gas. |
| `ne_adm0_a3` | string | Added by this mirror: the Natural Earth 1:10m admin-0 code (ADM0_A3, mostly ISO 3166-1 alpha-3) of the country polygon that holds the source point, or of the nearest one within 0.25 degrees. NULL further out at sea. Replaces Climate TRACE's iso3_country, which is GADM data. Natural Earth draws some borders differently from GADM, so a few sources near borders fall in another country. |
| `ne_country` | string | Added by this mirror: the Natural Earth NAME of that country. |
| `geometry` | geometry | Added by this mirror: Point at (lon, lat) from the CSV, WKB, OGC:CRS84. Climate TRACE: approximate location; for an aggregated source (county, urban area, ...) the centroid of the area. |
| `bbox` | struct | Added by this mirror: bounding box of the geometry (xmin, ymin, xmax, ymax), the GeoParquet covering column. Filter on it to skip row groups. |

## Columns of manufacturing-sources.parquet

| Column | Type | Meaning |
|---|---|---|
| `source_id` | int64 | Climate TRACE source id; joins to source_id in the subsector files. |
| `subsector` | string | Subsector of the source; the item id of its subsector file. |
| `source_name` | string | As in the subsector files (NULL for GADM-aggregated sources). From the latest time step. |
| `source_type` | string | As in the subsector files. From the latest time step. |
| `geometry_ref` | string | As in the subsector files. |
| `capacity` | double | capacity of the latest co2e_100yr time step. |
| `capacity_units` | string | Units of capacity. |
| `ne_adm0_a3` | string | Natural Earth country code, as in the subsector files. |
| `ne_country` | string | Natural Earth country name, as in the subsector files. |
| `summary_year` | int32 | The calendar year the totals below cover: the latest year in which the sector's co2e_100yr rows cover all twelve months. Recorded per collection as climatetrace:summary_year. |
| `co2e_100yr` | double | Added by this mirror: total CO2-equivalent, 100-year GWP (IPCC AR6) emitted in summary_year, in tonnes of CO2-equivalent: the sum of emissions_quantity over that year's rows of this gas. NULL when the source reported no row of this gas in that year. |
| `co2e_20yr` | double | Added by this mirror: total CO2-equivalent, 20-year GWP (IPCC AR6) emitted in summary_year, in tonnes of CO2-equivalent: the sum of emissions_quantity over that year's rows of this gas. NULL when the source reported no row of this gas in that year. |
| `co2` | double | Added by this mirror: total carbon dioxide emitted in summary_year, in tonnes: the sum of emissions_quantity over that year's rows of this gas. NULL when the source reported no row of this gas in that year. |
| `ch4` | double | Added by this mirror: total methane emitted in summary_year, in tonnes: the sum of emissions_quantity over that year's rows of this gas. NULL when the source reported no row of this gas in that year. |
| `n2o` | double | Added by this mirror: total nitrous oxide emitted in summary_year, in tonnes: the sum of emissions_quantity over that year's rows of this gas. NULL when the source reported no row of this gas in that year. |
| `confidence_co2e_100yr` | string | Added by this mirror: the most frequent confidence_emissions_quantity of the source's co2e_100yr rows in summary_year. |
| `months_reported` | int64 | Added by this mirror: distinct months with a co2e_100yr row in summary_year. 12 for a source that reported all year; 0 for one with no row that year. |
| `geometry` | geometry | Point, as in the subsector files (the latest time step's location). |
| `bbox` | struct | Bounding box of the geometry, the GeoParquet covering column. |

## Provenance

Converted from the Climate TRACE v5.10.0 sector packages `manufacturing.zip`, one per gas, at `https://downloads.climatetrace.org/v5.10.0/sector_packages/<gas>/manufacturing.zip` (the `source-*` assets, with size and checksum). For each subsector, the emissions-sources CSV of each gas is joined to its confidence CSV, the five gases are stacked, the excluded fields are dropped, a point geometry is built from `lon` and `lat`, the Natural Earth country is attached, and the rows are ordered along a Hilbert curve, then by `source_id` and `start_time`. Each row group holds one stretch of the curve as one block per gas, so a bounding-box filter skips the row groups elsewhere. No value is changed. The build is [`tools/build.py`](https://github.com/portolan-mirrors/climate-trace/blob/main/tools/build.py); [README](https://github.com/portolan-mirrors/climate-trace#how-this-mirror-stays-current) explains the weekly sync.

Climate TRACE's methodology documents per subsector are in [methodology-documents](https://github.com/climatetracecoalition/methodology-documents). Earlier releases are archived by Climate TRACE on [Zenodo](https://zenodo.org/records/19952746).
