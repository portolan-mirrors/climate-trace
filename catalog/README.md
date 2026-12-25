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

## Units

`emissions_quantity` is in metric tonnes of the gas in `gas`. `co2e_100yr` and `co2e_20yr` are tonnes of
CO2-equivalent with the IPCC Sixth Assessment Report global warming potentials over 100 and 20 years. Each
collection README has the full schema, the confidence fields, and what Climate TRACE publishes about
uncertainty.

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

## Provenance

Converted from the sector packages at `https://downloads.climatetrace.org/<release>/sector_packages/<gas>/<sector>.zip`,
one per greenhouse gas, and the city layer of `<release>/reference/geometries.gpkg.zip`. Each collection lists
its source packages as `source` assets with size and checksum. Climate TRACE keeps every release at its own
prefix of that bucket, and archives earlier releases on [Zenodo](https://zenodo.org/records/19952746). The
build, the weekly sync and the gates are in the
[source repository](https://github.com/portolan-mirrors/climate-trace).
