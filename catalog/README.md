# Climate TRACE emissions inventory: greenhouse-gas emissions by source

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/catalog.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

A mirror of the [Climate TRACE](https://climatetrace.org) emissions inventory as GeoParquet and vector tiles.
Climate TRACE is a coalition that estimates the greenhouse-gas emissions of individual power plants, steel
mills, cement plants, mines, oil and gas fields, ports, airports, landfills and cattle operations, and of
aggregated sources such as the road traffic or the forest fires of a district. It models them from satellite
and other remote sensing, machine learning and public data, and publishes them as CSV
[sector packages](https://climatetrace.org/data). This catalog converts those packages and keeps the copy
current. The release it holds is the `version` field of the catalog and of each collection.

## Collections

One collection per Climate TRACE sector, and one for the city boundaries that city-level sources refer to.

| Collection | What it holds |
|---|---|
| [power](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/power/collection.json) | Electricity generation at individual power plants |
| [manufacturing](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/manufacturing/collection.json) | Steel, cement, aluminium, chemicals, pulp and paper and other plants |
| [fossil-fuel-operations](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/fossil-fuel-operations/collection.json) | Coal mines, oil and gas fields, refineries |
| [mineral-extraction](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/collection.json) | Bauxite, copper and iron mines |
| [transportation](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/transportation/collection.json) | Airports, ports, and road transport by area |
| [buildings](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/buildings/collection.json) | Residential and non-residential fuel use by area |
| [waste](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/waste/collection.json) | Landfills and wastewater treatment plants |
| [agriculture](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/collection.json) | Cattle operations, and pasture, rice, fertilizer and crop emissions by area |
| [forestry-and-land-use](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/forestry-and-land-use/collection.json) | Forest clearing, fires, net carbon change and reservoirs by area |
| [city-boundaries](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/city-boundaries/collection.json) | GHSL functional urban areas that city-level sources are aggregated to |

Each sector collection has:

- one item per subsector, with one GeoParquet file of every source, month and gas: CO2, CH4, N2O and their
  CO2-equivalents over 100 and 20 years (IPCC AR6), in tonnes, with Climate TRACE's confidence level for each
  value;
- `<sector>-sources.parquet`, one row per source with its totals for the latest full year (NULL geometry where
  Climate TRACE gives no coordinates);
- vector tiles of those points, with one style per gas, a confidence style and a subsector style;
- `items.parquet`, the items as stac-geoparquet.

The fluorinated-gases sector package holds country totals only, with no emissions sources, so it is not a
collection here.

## Units, confidence and uncertainty

- `emissions_quantity` is in metric tonnes of the gas named in `gas`: `co2e_100yr`, `co2e_20yr`, `co2`, `ch4`,
  `n2o`.
- `co2e_100yr` and `co2e_20yr` combine CO2, CH4 and N2O as CO2-equivalents with the IPCC Sixth Assessment Report
  (AR6) global warming potentials over 100 and 20 years, in tonnes of CO2-equivalent. Adding them to the
  single-gas rows counts the same emissions twice.
- Each source has one row per time step per gas; `temporal_granularity` names the step and `start_time` and
  `end_time` bound it (UTC).
- The data guide: a zero means the gas is not emitted; an empty value means no estimate yet (NULL here). A
  negative value is a net removal (for example forest regrowth).
- The `confidence_*` columns are Climate TRACE's qualitative confidence in each value (very high, high, medium,
  low, very low), from the `_confidence` CSV of each subsector, joined on `source_id`, `start_time` and `gas`.
  `confidence_emissions_quantity` grades `emissions_quantity`.
- Climate TRACE publishes no numeric uncertainty (no error bars or ranges) in these files. Where a subsector
  documents how it treats uncertainty, it does so in an `other<n>` field; each collection README names it.
- `activity`, `capacity` and `capacity_factor` have unit columns or units in the data schema; `emissions_factor`
  differs by gas. What they hold differs by subsector: each collection README quotes the data schema. The names
  of `other1` to `other10` come from each row's own `other<n>_def`; the README adds the schema's unit where the
  schema names the same field and quotes it where it names another.

## Licence and what was removed

Climate TRACE data is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the exceptions
in the [terms](https://climatetrace.org/terms) and the data guide. This mirror:

- drops `iso3_country`, because Climate TRACE takes country codes, names and boundaries from GADM 4.1, whose
  [licence](https://gadm.org/license.html) does not allow redistribution, and adds `ne_adm0_a3` and
  `ne_country` from [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) (public domain)
  instead;
- sets `source_name` to NULL for sources aggregated to a GADM area, because those names are GADM's;
- does not mirror the GADM boundary layer of Climate TRACE's geometries download;
- does not mirror the ownership files (Global Energy Monitor data, excluded from CC BY 4.0) or the
  country-total files;
- lists the third-party terms (EDGAR, CEDS, E-PRTR, US EPA, Canada GHGRP, Israel PRTR) on the collections
  where Climate TRACE reproduces source-level estimates from them.

Cite: Climate TRACE (2026), Climate TRACE Emissions Inventory, with the release number from `version`,
https://climatetrace.org [Date Accessed]. Each collection's `sci:citation` has the full text.

## How to read it

Read [AGENTS.md](./AGENTS.md) for the layout, join keys and the traps, then the collection guides.

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, round(sum(co2e_100yr) / 1e6, 1) AS mt_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/power/power-sources.parquet')
GROUP BY subsector;
```

## Columns

The subsector files of every sector share one schema, and so do the sources files. `table:columns` on each
collection carries the same descriptions.

<!-- columns:begin -->

### Subsector files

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
| `geometry` | geometry | Added by this mirror: Point at (lon, lat) from the CSV, WKB, OGC:CRS84. Climate TRACE: approximate location; for an aggregated source (county, urban area, ...) the centroid of the area. NULL when Climate TRACE publishes no coordinates for the source: a bounding-box filter leaves those rows out, and a city-aggregated one still joins to city-boundaries by geometry_ref. |
| `bbox` | struct | Added by this mirror: bounding box of the geometry (xmin, ymin, xmax, ymax), the GeoParquet covering column. Filter on it to skip row groups. Its members are NULL where geometry is NULL; find unlocated rows with geometry IS NULL. |

### Sources files (`<sector>-sources.parquet`)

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
| `geometry` | geometry | Point, as in the subsector files (the latest time step's location); NULL for a source published without coordinates, which the vector tiles leave out. |
| `bbox` | struct | Bounding box of the geometry, the GeoParquet covering column. |

<!-- columns:end -->

## Provenance

Converted from the sector packages at `https://downloads.climatetrace.org/<release>/sector_packages/<gas>/<sector>.zip`,
one per greenhouse gas, and the city layer of `<release>/reference/geometries.gpkg.zip`. Each collection lists
its source packages as `source` assets with size and checksum. For each subsector, the emissions-sources CSV of
each gas is joined to its confidence CSV, the excluded fields are dropped, a point geometry is built from `lon`
and `lat`, and the Natural Earth country is attached. The rows are ordered along a Hilbert curve, then by
`source_id` and `start_time`; each row group holds one stretch of the curve as one block per gas, so a
bounding-box filter skips the row groups elsewhere. No value is changed. Climate TRACE keeps every release at
its own prefix of that bucket, and archives earlier releases on [Zenodo](https://zenodo.org/records/19952746).
The build, the weekly sync and the gates are in the
[source repository](https://github.com/portolan-mirrors/climate-trace).
