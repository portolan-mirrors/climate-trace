# Climate TRACE mirror: agent guide

Every claim here is quoted from Climate TRACE's data guide (`about_the_data.pdf`, the `about-the-data` asset
of each collection) or measured from the data with the query beside it.

Root: `https://data.source.coop/portolan-mirrors/climate-trace/catalog.json`. S3, no credentials:
`s3://us-west-2.opendata.source.coop/portolan-mirrors/climate-trace/` (in DuckDB, `SET s3_region =
'us-west-2'; SET s3_url_style = 'path';`).

## Layout

- `<sector>/collection.json` for nine sectors: power, manufacturing, fossil-fuel-operations,
  mineral-extraction, transportation, buildings, waste, agriculture, forestry-and-land-use.
- `<sector>/<subsector>/<subsector>.parquet`: one item per subsector. One row per `source_id`, `start_time`
  and `gas`. Every subsector file of every sector has the same columns (`table:columns`).
- `<sector>/<sector>-sources.parquet`: one row per `source_id`, with totals per gas for
  `climatetrace:summary_year`.
- `<sector>/<sector>.pmtiles`: points of the sources file, layer `sources`.
- `city-boundaries/city-boundaries.parquet`: urban-area polygons, keyed by `geometry_ref`.

Read the collection `AGENTS.md` before you query a sector: it names the subsectors and has tested recipes.

## Traps that give wrong answers

- The subsector files are long: five gases per source and time step. `co2e_100yr` and `co2e_20yr` already
  contain CO2, CH4 and N2O. Filter `gas` before you sum `emissions_quantity`.
- Units are metric tonnes; tonnes of CO2-equivalent for the `co2e_*` gases, with IPCC AR6 global warming
  potentials over 100 and 20 years.
- There is no `iso3_country`. Use `ne_adm0_a3` (Natural Earth, derived by this mirror from the source
  point). Climate TRACE's own country attribution follows GADM and can differ near borders.
- `source_name` is NULL for sources aggregated to GADM areas.
- Aggregated sources (a district's road traffic, a district's cropland) sit at the centroid of their area.
  Do not treat them as facilities.
- Negative `emissions_quantity` is a net removal; NULL is "not yet estimated".
- A release can revise every past month. The release is `version` on each collection; compare releases by it,
  not by date.
- Geometry is a point, OGC:CRS84: the source's location, or for an aggregated source the centroid of its area.
  A source without coordinates has a NULL `geometry` (and NULL `bbox` members): a bounding-box filter and the
  tiles leave it out. Find such rows with `geometry IS NULL`.
- `other1` to `other10` are text whose meaning changes by subsector; each row's `other<n>_def` names the field.
  Each collection's AGENTS.md lists those names, with the data schema's unit where it agrees; cast after
  checking.
- The sources files total `summary_year` only. For other years, aggregate the subsector files.

## Joins

- Subsector file to sources file: `source_id` (unique in the sources file).
- Any sector to city-boundaries: `geometry_ref` = `ghs-fua_<id>` (unique in city-boundaries).
- Across sectors: `source_id` identifies a source within its subsector. The data guide says a source is
  "a unique combination of facility name, country, source type, and subsector".

<!-- claim: SELECT source_id FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/power/power-sources.parquet') GROUP BY 1 HAVING count(*) > 1 LIMIT 5 -->

## A first query

The power sector's biggest emitters of the summary year:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT source_name, ne_country, summary_year, round(co2e_100yr / 1e6, 2) AS mt_co2e_100yr
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/power/power-sources.parquet')
ORDER BY co2e_100yr DESC NULLS LAST
LIMIT 10;
```
