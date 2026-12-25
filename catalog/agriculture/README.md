# Agriculture: Climate TRACE emissions by source

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/collection.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The agriculture sector of the [Climate TRACE](https://climatetrace.org) emissions inventory, release v5.10.0. Cattle feedlots and dairies (enteric fermentation and manure management), and pasture, rice, fertilizer, manure, crop-residue and cropland-fire emissions aggregated by administrative area. Climate TRACE models each source's emissions from satellite and other remote sensing, machine learning and public data. This collection converts its CSV sector package to GeoParquet and vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.

## Subsectors

One item per subsector, each with one GeoParquet file of every source, time step and gas, with the confidence levels joined on (row counts in `table:row_count`). What a source, its activity and its capacity are, as Climate TRACE's data schema (the `data-schema` asset) defines them for this release's downloads:

| Subsector | A source is | Located as | Activity | Capacity | Data |
|---|---|---|---|---|---|
| [crop-residues](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/crop-residues/crop-residues.json) | GADM or GHS-FUA (`crop-residues-gadm-0-1-2`) | GADM areas, urban areas | Crop residue on soil (Tonnes of N) | Total harvested area in the specific area (A) (hectares) | [crop-residues.parquet](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/crop-residues/crop-residues.parquet) |
| [cropland-fires](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/cropland-fires/cropland-fires.json) | GADM or GHS-FUA (`cropland-fires-gadm-0-1-2`) | GADM areas, urban areas | Cropland area burned (area [ha]) | Cropland area in the specific area (A) (hectares) | [cropland-fires.parquet](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/cropland-fires/cropland-fires.parquet) |
| [enteric-fermentation-cattle-operation](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/enteric-fermentation-cattle-operation/enteric-fermentation-cattle-operation.json) | internal_identifier (`confined-animal-facility`) | individual sources | Total actual number of animals (animal head(s)) | Total potential number of animals (animal head(s)) | [enteric-fermentation-cattle-operation.parquet](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/enteric-fermentation-cattle-operation/enteric-fermentation-cattle-operation.parquet) |
| [enteric-fermentation-cattle-pasture](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/enteric-fermentation-cattle-pasture/enteric-fermentation-cattle-pasture.json) | internal_identifier (`pasture-land-gadm-0-1-2`) | GADM areas, urban areas | Estimated number of pasture-supported cattle assigned to each grid cell (animal head(s)) | Relative pasture support available within each grid cell. (unitless) | [enteric-fermentation-cattle-pasture.parquet](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/enteric-fermentation-cattle-pasture/enteric-fermentation-cattle-pasture.parquet) |
| [manure-applied-to-soils](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-applied-to-soils/manure-applied-to-soils.json) | GADM or GHS-FUA (`manure-applied-to-soils-gadm-0-1-2`, `manure-applied-to-soils-grid-9km-by-9km`) | GADM areas, urban areas | Total nitrogen applied in the area (Tonnes of N) | Total harvested area in the specific area (A) (hectares) | [manure-applied-to-soils.parquet](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-applied-to-soils/manure-applied-to-soils.parquet) |
| [manure-left-on-pasture-cattle](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-left-on-pasture-cattle/manure-left-on-pasture-cattle.json) | GADM or GHS-FUA (`pasture-land-gadm-0-1-2`) | GADM areas, urban areas | Estimated number of pasture-supported cattle assigned to each grid cell (animal head(s)) | Relative pasture support available within each grid cell. (unitless) | [manure-left-on-pasture-cattle.parquet](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-left-on-pasture-cattle/manure-left-on-pasture-cattle.parquet) |
| [manure-management-cattle-operation](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-management-cattle-operation/manure-management-cattle-operation.json) | N/A (`confined-animal-facility`) | individual sources | Total actual number of animals (animal head(s)) | Total potential number of animals (animal head(s)) | [manure-management-cattle-operation.parquet](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-management-cattle-operation/manure-management-cattle-operation.parquet) |
| [rice-cultivation](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/rice-cultivation/rice-cultivation.json) | GADM or GHS-FUA (`rice-paddies-area`) | GADM areas, urban areas | Effective Harvested Area (area [ha]) | Rice field area in the specific area (A) (hectares) | [rice-cultivation.parquet](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/rice-cultivation/rice-cultivation.parquet) |
| [synthetic-fertilizer-application](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/agriculture/synthetic-fertilizer-application/synthetic-fertilizer-application.json) | GADM or GHS-FUA (`fertilizer-application-cropland-gadm-0-1-2`) | GADM areas, urban areas | Total nitrogen applied in the area (kg of N) | Total harvested area in the specific area (A) (hectares) | [synthetic-fertilizer-application.parquet](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/synthetic-fertilizer-application/synthetic-fertilizer-application.parquet) |

[`agriculture-sources.parquet`](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet) has one row per source of every subsector with its total of each gas over 2025, the latest calendar year in which this sector's co2e_100yr rows cover all twelve months (`climatetrace:summary_year`). The vector tiles [`agriculture.pmtiles`](https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture.pmtiles) (layer `sources`) draw its rows that have a location. Sources without coordinates, by subsector:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet')
GROUP BY 1 ORDER BY 1;
```

## Fields that differ by subsector

The columns are the same in every sector ([column reference](../README.md#columns)); what `source_type`, `activity`, `capacity`, `emissions_factor` and `other1` to `other10` hold differs by subsector. `source_type`, `emissions_factor` and `capacity_factor` are quoted from the data schema; the names of the other fields are the ones this release's rows carry in `other<n>_def`, with the schema's unit where it names the same field and its own name quoted where it names another:

- **crop-residues**: `emissions_factor`: Tonnes of [gas] per Tonnes of Crop residue; `capacity_factor`: Average crop residue on the ground (Tonnes per ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area; `other9`: FUA_population_2015; time step: month.
- **cropland-fires**: `emissions_factor`: t of [gas] per ha burned; `capacity_factor`: Fraction cropland burned (unitless); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **enteric-fermentation-cattle-operation**: `source_type`: dairy or beef cattle; `emissions_factor`: t of [gas] per animal head(s); `capacity_factor`: Facility utilization (unitless); `other1`: Estimated start year for when operation was active and generating emissions (Year); `other2`: Total head of cattle estimate approach (floor, ceiling, fill, lnr_model, and reported_capacity); `other3`: Approach to identify the cattle operation (“ct_syn_ai”: Climate TRACE and RAIC lab ai. ”earthindex”:Earth Index model approach); `other4`: Estimated facility size. If blank, no facility size provided (Hectares); `other5`: Capacity factor (0-1); `other6`: Death and loss factor (0-1); `other7`: Original IPCC enteric fermentation emissions factor (kg CH4 head-1 yr-1); time step: month.
- **enteric-fermentation-cattle-pasture**: `emissions_factor`: t of [gas] per animal head(s); `capacity_factor`: Spatial cattle presence within each grid cell (animal heads(s)); `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **manure-applied-to-soils**: `emissions_factor`: t of [gas] per kg of N; `capacity_factor`: Average Nitrogen fertilizer rate (kg of N per ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other8`: FUA_Area; `other9`: FUA_population_2015; time step: month.
- **manure-left-on-pasture-cattle**: `emissions_factor`: t of [gas] per animal head(s); `capacity_factor`: Spatial cattle presence within each grid cell (animal heads(s)); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; time step: month.
- **manure-management-cattle-operation**: `source_type`: dairy or beef cattle; `emissions_factor`: t of [gas] per animal head(s); `capacity_factor`: Facility utilization (unitless); `other1`: Estimated start year for when operation was active and generating emissions (Year); `other2`: Total head of cattle estimate approach (floor, ceiling, fill, lnr_model, and reported_capacity); `other3`: Approach to identify the cattle operation (“ct_syn_ai”: Climate TRACE and RAIC lab ai. ”earthindex”:Earth Index model approach); `other4`: Annual average N excretion per head of species/category T in the country (kg N animal-1 yr-1); `other5`: EF3: Emission factor for direct N2O emissions from manure management system S in the country (kg N2O-N/kg N in manure management system S); `other6`: Percent of managed manure nitrogen for livestock category T that volatilises as NH3 and NOx in the manure management system (fraction); `other7`: EF4: Emission factor for N2O emissions from atmospheric deposition of nitrogen on soils and water surfaces (kg N2O–N (kg NH3–N + NOX–N volatilised)-1); `other8`: Percent of managed manure nitrogen losses for livestock category T due to runoff and leaching during solid and liquid storage of manure (Fraction); `other9`: EF5: Emission factor for N2O emissions from nitrogen leaching and runoff (kg N2O–N (kg N leaching/runoff) -1); `other10`: Manure management system(s) at operation and the number of systems identified. i.e. “{liquid_slurry:2}” indicates there are two liquid slurry manure management systems at that location (Manure management systems defined: ”liquid_slurry”, which includes “pond” and “unknown”; ”aerobic_treatment”; ”solid_storage”; ”anaerobic_digestor”;); time step: month.
- **rice-cultivation**: `emissions_factor`: t of [gas] per harvested ha; `capacity_factor`: Average harvest intensity for given area (unitless); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other4`: Rice yield per year for a given area; `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.
- **synthetic-fertilizer-application**: `emissions_factor`: t of [gas] per kg of N; `capacity_factor`: Average Nitrogen fertilizer rate (kg of N per ha); `other1`: Id: level 1 GADM; `other2`: Id: level 2 GADM; `other3`: Aggregation_type; `other4`: Direct Emissions (Tonnes N2O); `other5`: Direct Emissions Factor (t of Direct N2O per kg of N fertilizer); `other7`: Indirect Emissions Factor (t of indirect N2O per kg of N Fertilizer); `other8`: FUA_Area (square_km); `other9`: FUA_population_2015; time step: month.

Units, gases, the confidence levels and what Climate TRACE says about uncertainty are the same for every sector: see the [catalog README](../README.md#units-confidence-and-uncertainty). No subsector of this sector has an other field about uncertainty.

## Licence

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the Climate TRACE [terms](https://climatetrace.org/terms), with the fields every sector drops for licence reasons listed in the [catalog README](../README.md#licence-and-what-was-removed). In this sector that includes the GADM region names of `crop-residues`, `cropland-fires`, `enteric-fermentation-cattle-pasture`, `manure-applied-to-soils`, `manure-left-on-pasture-cattle`, `rice-cultivation`, `synthetic-fertilizer-application`, whose `source_name` is NULL.

Climate TRACE reproduces some source-level estimates in this sector from third parties, whose own terms allow redistribution with attribution, so the collection `license` is `other` with a link for each:

- [EDGAR Community GHG Database (European Commission JRC), CC BY 4.0: source-level cropland fires](https://edgar.jrc.ec.europa.eu/)
- [CEDS (PNNL), CC BY 4.0](https://www.pnnl.gov/projects/ceds)

> Climate TRACE (2026), Climate TRACE Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed]. Converted to GeoParquet by Portolan Mirrors (https://source.coop/portolan-mirrors/climate-trace).

## Quick start

The ten biggest emitters of 2025 in this sector (DuckDB):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/agriculture-sources.parquet')
ORDER BY co2e_100yr DESC NULLS LAST
LIMIT 10;
```

Yearly totals by gas for manure-management-cattle-operation in the United States, with the months each year covers (a release's last year may be partial; fewer than 12 months means incomplete coverage):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT year(start_time) AS year, gas, count(DISTINCT month(start_time)) AS months,
       round(sum(emissions_quantity)) AS tonnes
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/agriculture/manure-management-cattle-operation/manure-management-cattle-operation.parquet')
WHERE ne_adm0_a3 = 'USA'
GROUP BY ALL
ORDER BY year, gas;
```

## Styles

Circles over the vector tiles; the browser shows no legend for circle layers, so the classes are in each description.

| Style | What it shows |
|---|---|
| [co2e-100yr](./styles/co2e-100yr.json) (default) | Each source coloured by its 2025 total of co2e_100yr (t CO2e), light to dark at 100 t, 200 t, 2 kt, 10 kt, 100 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_100yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [co2e-20yr](./styles/co2e-20yr.json) | Each source coloured by its 2025 total of co2e_20yr (t CO2e), light to dark at 200 t, 1 kt, 5 kt, 20 kt, 200 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no co2e_20yr row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [ch4](./styles/ch4.json) | Each source coloured by its 2025 total of ch4 (t), light to dark at 2 t, 10 t, 20 t, 200 t, 2 kt (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no ch4 row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [n2o](./styles/n2o.json) | Each source coloured by its 2025 total of n2o (t), light to dark at 0.2 t, 0.5 t, 5 t, 20 t, 200 t (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no n2o row that year or a negative total (net removals). Sources over 1 Mt are drawn larger. |
| [confidence](./styles/confidence.json) | Each source coloured by Climate TRACE's confidence in its co2e_100yr emissions (the most frequent level over 2025): high, medium, low, very low, from green to red. Grey: no level reported. |
| [subsector](./styles/subsector.json) | Each source coloured by its Climate TRACE subsector: crop-residues, cropland-fires, enteric-fermentation-cattle-operation, enteric-fermentation-cattle-pasture, manure-applied-to-soils, manure-left-on-pasture-cattle, manure-management-cattle-operation, rice-cultivation, synthetic-fertilizer-application. |

## Provenance

Converted from `agriculture.zip` of release v5.10.0, one package per gas at `https://downloads.climatetrace.org/v5.10.0/sector_packages/<gas>/agriculture.zip` (the `source-*` assets, with size and checksum). No value is changed; the conversion is described in the [catalog README](../README.md#provenance) and done by [`tools/build.py`](https://github.com/portolan-mirrors/climate-trace/blob/main/tools/build.py). Methodology per subsector: [Climate TRACE methodology documents](https://github.com/climatetracecoalition/methodology-documents).
