# Climate TRACE city boundaries (GHSL functional urban areas)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/city-boundaries/collection.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The boundaries of the cities that Climate TRACE aggregates emissions to: the city_aggregation_boundaries layer of Climate TRACE's geometries.gpkg, one MultiPolygon per functional urban area, keyed by geometry_ref (ghs-fua_<id>). Join it to the sector files on geometry_ref to map city-level sources as areas. The boundaries are the [GHSL Functional Urban Areas 2019](https://human-settlement.emergency.copernicus.eu/ghs_fua.php) of the European Commission JRC, CC BY 4.0. Climate TRACE's iso3_country column is dropped, as in the sector collections. The gadm_aggregation_boundaries layer is not mirrored: it is GADM 4.1, whose licence does not allow redistribution. See [README](README.md) and [AGENTS.md](AGENTS.md).

## Files

- [`city-boundaries.parquet`](https://data.source.coop/portolan-mirrors/climate-trace/city-boundaries/city-boundaries.parquet): GeoParquet, one row per functional urban area. The row count is `table:row_count` on the collection.
- [`city-boundaries.pmtiles`](https://data.source.coop/portolan-mirrors/climate-trace/city-boundaries/city-boundaries.pmtiles): vector tiles, layer `cities`.

## Licence

The boundaries are the [GHSL Functional Urban Areas 2019](https://human-settlement.emergency.copernicus.eu/ghs_fua.php) of the European Commission Joint Research Centre, CC BY 4.0, as Climate TRACE ships them in `geometries.gpkg` (v5.10.0). Climate TRACE's `iso3_country` column is dropped, as in the sector collections, because Climate TRACE takes country codes from GADM. The `gadm_aggregation_boundaries` layer of the same GeoPackage is not mirrored: it is GADM 4.1, whose [licence](https://gadm.org/license.html) does not allow redistribution.

Cite both: European Commission, Joint Research Centre, GHSL Functional Urban Areas (2019); and Climate TRACE (2026), Climate TRACE Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed].

## Quick start

Road-transport emissions of the ten biggest-emitting urban areas, as polygons:

```sql
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
SELECT c.name, round(s.co2e_100yr) AS t_co2e_100yr, ST_Area_Spheroid(c.geometry) / 1e6 AS km2, c.geometry
FROM read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/transportation/transportation-sources.parquet') s
JOIN read_parquet('https://data.source.coop/portolan-mirrors/climate-trace/city-boundaries/city-boundaries.parquet') c USING (geometry_ref)
WHERE s.subsector = 'road-transportation'
ORDER BY s.co2e_100yr DESC NULLS LAST LIMIT 10;
```

## Columns

| Column | Type | Meaning |
|---|---|---|
| `geometry_ref` | string | ghs-fua_&lt;id&gt;: the geometry_ref that city-aggregated sources carry. |
| `name` | string | Name of the functional urban area, as Climate TRACE publishes it. |
| `alternate_names` | string | Local-script name of the area, as Climate TRACE publishes it. |
| `geometry` | geometry | MultiPolygon boundary of the functional urban area, OGC:CRS84. |
| `bbox` | struct | Bounding box of the geometry, the GeoParquet covering column. |

## Styles

| Style | What it shows |
|---|---|
| [boundaries](./styles/boundaries.json) (default) | Each functional urban area as a translucent teal polygon with a darker outline. |
