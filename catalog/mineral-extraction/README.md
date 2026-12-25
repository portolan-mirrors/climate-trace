# Mineral extraction: Climate TRACE emissions by source

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/collection.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The mineral extraction sector of the [Climate TRACE](https://climatetrace.org) emissions inventory, release v5.10.0. Bauxite, copper and iron mines. Climate TRACE models each source's emissions from satellite and other remote sensing, machine learning and public data. This collection converts its CSV sector package to GeoParquet and vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.

## Subsectors

One item per subsector, each with one GeoParquet file of every source, time step and gas, with the confidence levels joined on (row counts in `table:row_count`). What a source, its activity and its capacity are, as Climate TRACE's data schema (the `data-schema` asset) defines them for this release's downloads:

| Subsector | A source is | Located as | Activity | Capacity | Data |
|---|---|---|---|---|---|
| [bauxite-mining](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/bauxite-mining/bauxite-mining.json) | Mine Name (`bauxite-mine`) | individual sources | Bauxite ore extracted (t of bauxite ore) | Metal resource contained in the mine (Tonnes) | [bauxite-mining.parquet](https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/bauxite-mining/bauxite-mining.parquet) |
| [copper-mining](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/copper-mining/copper-mining.json) | Mine Name (`copper-mine`) | individual sources | Copper ore extracted (t of copper ore) | Metal resource contained in the mine (Tonnes) | [copper-mining.parquet](https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/copper-mining/copper-mining.parquet) |
| [iron-mining](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/iron-mining/iron-mining.json) | Mine Name (`iron-mine`) | individual sources | Iron ore extracted (t of iron ore) | Metal resource contained in the mine (Tonnes) | [iron-mining.parquet](https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/iron-mining/iron-mining.parquet) |

[`mineral-extraction-sources.parquet`](https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/mineral-extraction-sources.parquet) has one row per source of every subsector with its total of each gas over 2025, the latest calendar year in which this sector's co2e_100yr rows cover all twelve months (`climatetrace:summary_year`). The vector tiles [`mineral-extraction.pmtiles`](https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/mineral-extraction.pmtiles) (layer `sources`) draw its rows that have a location. Sources without coordinates, by subsector:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/mineral-extraction-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## Fields that differ by subsector

The columns are the same in every sector ([column reference](../README.md#columns)); what `source_type`, `activity`, `capacity`, `emissions_factor` and `other1` to `other10` hold differs by subsector. `source_type`, `emissions_factor` and `capacity_factor` are quoted from the data schema; the names of the other fields are the ones this release's rows carry in `other<n>_def`, with the schema's unit where it names the same field and its own name quoted where it names another:

- **bauxite-mining**: `source_type`: mine type; `emissions_factor`: t of [gas] per t of bauxite ore; `capacity_factor`: Bauxite ore extraction rate (unitless); `other1`: Mine type (open pit, underground or both); `other2`: Mine status (Suspended', 'Closed', or 'Operating'); `other3`: Other minerals mined at this asset (Mineral type); time step: month.
- **copper-mining**: `source_type`: mine type; `emissions_factor`: t of [gas] per t of copper ore; `capacity_factor`: Copper ore extraction rate (unitless); `other1`: Mine type (open pit, underground or both); `other2`: Mine status (Suspended', 'Closed', or 'Operating'); `other3`: Other minerals mined at this asset (Mineral type); time step: month.
- **iron-mining**: `source_type`: mine type; `emissions_factor`: t of [gas] per t of iron ore; `capacity_factor`: Iron ore extraction rate (unitless); `other1`: Mine type (open pit, underground or both); `other2`: Mine status (Suspended', 'Closed', or 'Operating'); `other3`: Other minerals mined at this asset (Mineral type); time step: month.

Units, gases, the confidence levels and what Climate TRACE says about uncertainty are the same for every sector: see the [catalog README](../README.md#units-confidence-and-uncertainty). No subsector of this sector has an other field about uncertainty.

## Licence

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the Climate TRACE [terms](https://climatetrace.org/terms), with the fields every sector drops for licence reasons listed in the [catalog README](../README.md#licence-and-what-was-removed).

> Climate TRACE (2026), Climate TRACE Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed]. Converted to GeoParquet by Portolan Mirrors (https://source.coop/portolan-mirrors/climate-trace).

## Quick start

The ten biggest emitters of 2025 in this sector (DuckDB):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/mineral-extraction-sources.parquet')
ORDER BY co2e_100yr DESC NULLS LAST
LIMIT 10;
```

Yearly totals by gas for copper-mining in the United States, with the months each year covers (a release's last year may be partial; fewer than 12 months means incomplete coverage):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT year(start_time) AS year, gas, count(DISTINCT month(start_time)) AS months,
       round(sum(emissions_quantity)) AS tonnes
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/mineral-extraction/copper-mining/copper-mining.parquet')
WHERE ne_adm0_a3 = 'USA'
GROUP BY ALL
ORDER BY year, gas;
```

## Styles

Circles over the vector tiles; the browser shows no legend for circle layers, so the classes are in each description.

| Style | What it shows |
|---|---|
| [co2e-100yr](./styles/co2e-100yr.json) (default) | Each source coloured by its 2025 total of co2e_100yr (t CO2e), light to dark at 50 kt, 100 kt, 200 kt, 500 kt, 1 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_100yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2e-20yr](./styles/co2e-20yr.json) | Each source coloured by its 2025 total of co2e_20yr (t CO2e), light to dark at 50 kt, 100 kt, 200 kt, 500 kt, 1 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_20yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2](./styles/co2.json) | Each source coloured by its 2025 total of co2 (t), light to dark at 50 kt, 100 kt, 200 kt, 500 kt, 1 Mt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [confidence](./styles/confidence.json) | Each source coloured by Climate TRACE's confidence in its co2e_100yr emissions (the most frequent level over 2025): very low, from green to red. Grey: no level reported. |
| [subsector](./styles/subsector.json) | Each source coloured by its Climate TRACE subsector: bauxite-mining, copper-mining, iron-mining. |

## Provenance

Converted from `mineral_extraction.zip` of release v5.10.0, one package per gas at `https://downloads.climatetrace.org/v5.10.0/sector_packages/<gas>/mineral_extraction.zip` (the `source-*` assets, with size and checksum). No value is changed; the conversion is described in the [catalog README](../README.md#provenance) and done by [`tools/build.py`](https://github.com/portolan-mirrors/climate-trace/blob/main/tools/build.py). Methodology per subsector: [Climate TRACE methodology documents](https://github.com/climatetracecoalition/methodology-documents).
