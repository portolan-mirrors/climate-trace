# Climate TRACE emissions inventory: Portolan catalog

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/climate-trace/catalog.json) · [Source repository](https://github.com/portolan-mirrors/climate-trace) · [Report a problem](https://github.com/portolan-mirrors/climate-trace/issues) · [Hosting repository](https://source.coop/portolan-mirrors/climate-trace)

The git-backed [Portolan](https://www.portolan-sdi.org/) mirror of the [Climate TRACE](https://climatetrace.org)
emissions inventory: modelled monthly emissions of CO2, CH4 and N2O, and their CO2-equivalents over 100 and 20
years, for individual power plants, factories, mines, oil and gas fields, ports, airports, landfills and
cattle operations, and for aggregated sources such as the road traffic of a district. Converted from the CSV
sector packages to GeoParquet and PMTiles.

- Published catalog: <https://data.source.coop/portolan-mirrors/climate-trace/catalog.json>
- Human-readable page: <https://source.coop/portolan-mirrors/climate-trace>
- Upstream: <https://climatetrace.org/data>, bucket `s3://downloads.climatetrace.org` (public, listable;
  no upstream STAC)
- Terms: <https://climatetrace.org/terms>
- Request: [portolan-data#44](https://github.com/portolan-sdi/portolan-data/issues/44)

Ten collections: one per Climate TRACE sector with emissions sources (power, manufacturing,
fossil-fuel-operations, mineral-extraction, transportation, buildings, waste, agriculture,
forestry-and-land-use), and city-boundaries, the GHSL urban areas that city-level sources refer to. In each
sector collection, one item per subsector holds one GeoParquet file of every source, month and gas with the
confidence levels joined on, and a sources file holds one point per source with its totals for the latest
full year, drawn as vector tiles with one style per gas. The release is recorded as `version` on the catalog
and every collection.

## Which release, and why

Climate TRACE's bucket keeps every release under its own prefix (`v5.10.0/`, `v5.14.0/`, ...). Up to
v5.10.0 (August 2026) each release has static sector packages, `<release>/sector_packages/<gas>/<sector>.zip`,
the files the download page links. From v5.11.0 the release prefixes hold only the data guide, the geometries
download and per-region files; the sector downloads moved to a form on climatetrace.org that builds a package
on request and asks for an email address. This mirror uses no form and no account, so it holds **v5.10.0**,
the newest release with open static packages. The sync picks up the next release that publishes them.

## Licence and what was removed

Climate TRACE data is CC BY 4.0 "with the exception of external datasets" listed in the
[terms](https://climatetrace.org/terms) and the data guide (`about_the_data.pdf`). This mirror:

| Upstream item | Why it is excluded or restricted | What the mirror does |
|---|---|---|
| `iso3_country` | The data guide: "Geographic boundaries and names (iso3_country data attribute)" are generated from GADM 4.1, whose [licence](https://gadm.org/license.html) forbids redistribution | Dropped. `ne_adm0_a3` and `ne_country` from Natural Earth 1:10m admin-0 (public domain) are attached by point-in-polygon instead |
| `source_name` of GADM-aggregated sources | These names are GADM region names | Set to NULL where `geometry_ref` starts with `gadm_`. `geometry_ref` (an identifier) is kept as the join key |
| `geometries.gpkg`, layer `gadm_aggregation_boundaries` | GADM 4.1 polygons | Not mirrored |
| `geometries.gpkg`, layer `city_aggregation_boundaries` | GHSL Functional Urban Areas 2019, EC JRC, CC BY 4.0 | Mirrored as `city-boundaries`, without its `iso3_country` |
| `*_emissions_sources_ownership_*.csv` | Global Energy Monitor ownership data, excluded from CC BY 4.0 | Not read |
| `*_country_emissions_*.csv` | Keyed by the GADM country code; several reproduced from EDGAR, FAOSTAT or CEDS | Not mirrored |
| Source-level estimates reproduced from EDGAR and CEDS (cropland fires), E-PRTR, US EPA FLIGHT and Israel PRTR (some other-manufacturing), US EPA FLIGHT and LMOP, Canada GHGRP and E-PRTR (some solid-waste-disposal) | Third-party data under its own terms; each allows redistribution with attribution | Kept. The agriculture, manufacturing and waste collections have `license: other` and a license link per source |
| Air-pollutant packages (PM2.5, NOx, SO2, ...) | Licence is the same; out of scope for this mirror (greenhouse gases) | Not mirrored |

The fluorinated-gases sector package holds country totals only, so it has no collection.

## Layout

| Path | What it is |
|---|---|
| `catalog/` | The published tree. Tracked: catalog, collection and item JSON, styles, READMEs, agent guides, thumbnails, icon. Generated and ignored: subsector GeoParquet, sources files, `items.parquet`, PMTiles |
| `tools/ct.py` | The upstream bucket layout, the CSV columns and types, the licence exclusions, and the CSV-to-GeoParquet conversion |
| `tools/build.py` | Downloads the packages and writes the data, the PMTiles and `state/release.json` |
| `tools/stac.py` | Writes the STAC, styles, `items.parquet` and collection docs from the state; reads no data |
| `tools/catalog_def.py`, `tools/schema.py`, `tools/styles.py`, `tools/docs.py` | Titles and links, column meanings, styles, collection docs |
| `tools/sync.py` | The weekly probe, the merge of per-runner build fragments, and the changed-file list |
| `tools/publish.py` | Syncs `catalog/` to the bucket. Dry run by default |
| `tools/thumbnail.sh` | Renders the thumbnails with chiitiler and the portolan-thumbnails skill |
| `state/release.json` | The release, upstream ETags and checksums, and per-file row hash, size and checksum |
| `tests/` | The gates. `python3 tests/run_all.py` runs them all |

## Rebuild

```bash
uv venv .venv
uv pip install --python .venv 'duckdb==1.5.6' 'pyarrow==27.0.0' 'shapely==2.2.0' \
  'stac-geoparquet==0.9.1' 'geoparquet-io==1.8.0' 'rashid>=0.5.2,<0.6.0' pyyaml boto3 pyflakes
npm install --global stac-node-validator@2.0.0
export PATH="$PWD/.venv/bin:$PATH"   # build.py runs gpio by name; tippecanoe must be on PATH
python tools/stac.py                 # STAC and docs only, from state/release.json
CI_LIGHT=1 python tests/run_all.py   # the gates as CI runs them, without the data
```

A metadata or documentation change needs only `tools/stac.py`. To rebuild the data (16.5 GB of zips, whose
CSV members are streamed through pyarrow; about 40 minutes with `--jobs 6` on a 36-core machine, with up to
about 15 GB of DuckDB spill in `CT_CACHE`):

```bash
export CT_CACHE=/big/scratch/disk
python tools/build.py --version v5.10.0 --jobs 6 --memory 5GB --threads 6
python tools/stac.py
python tests/run_all.py
```

`--raw DIR` reads an earlier download (`DIR/sector_packages/<gas>/<stem>.zip`, `DIR/reference/`) instead of
downloading. Thumbnails: `CHIITILER=/path/to/chiitiler SKILL=/path/to/portolan-thumbnails bash tools/thumbnail.sh`,
then `tools/stac.py` again for their checksums.

## Publishing

Data reaches the bucket through the sync workflow, or from a maintainer's machine. Metadata changes merged to
`main` publish themselves: [`publish.yml`](.github/workflows/publish.yml) runs `tools/publish.py --confirm
--tracked` with the org-wide OIDC role `arn:aws:iam::939788573396:role/source-coop-portolan-mirrors`. No
repository secret is involved. `tools/publish.py`'s preflight refuses to publish metadata whose data assets
are not in the bucket with the recorded size.

From a machine with source-coop CLI credentials:

```bash
eval "$(source-coop creds --format env)"
env -u AWS_PROFILE \
  PUBLISH_WRITE_PREFIX=s3://portolan-mirrors/climate-trace \
  PUBLISH_ENDPOINT_URL=https://data.source.coop \
  python tools/publish.py --confirm
```

`tools/publish.py` uploads only files whose bytes changed and never deletes. Above 64 MiB it compares by
size, so after a rebuild pass `--force --include <path>` for each file `tools/sync.py changed` lists.

## How this mirror stays current

Climate TRACE updates the inventory about monthly, as numbered releases. [`sync.yml`](.github/workflows/sync.yml)
runs every Monday at 07:23 UTC:

1. **probe**: `tools/sync.py probe` makes a few anonymous LIST requests on the upstream bucket. It looks for a
   release prefix newer than `state/release.json` that publishes every greenhouse-gas sector package, and
   compares the ETag and size of each recorded package and of `geometries.gpkg.zip` with the state. Nothing
   is downloaded. A newer release without packages (as v5.11.0 to v5.14.0 are today) is reported in the run
   summary and changes nothing. Most runs stop here.
2. **build**: one runner per due collection. A new release makes every collection due; a package
   republished in place makes only its sector due. The runner downloads that sector's five packages,
   runs `tools/build.py --state-out`, and uploads the files whose row hash changed
   (`tools/sync.py changed`) to `_staging/<run id>/` in the bucket, with the OIDC role. The live files are
   not touched.
3. **publish**: merges the fragments into `state/release.json` file by file (a file whose rows did not
   change keeps its recorded facts; a new release must bring every collection), rewrites the STAC and docs
   with `tools/stac.py`, and runs the gates. `tools/sync.py verify --staged` then checks every data file the new
   state records, by size and S3 ETag, against the bucket with the staged files laid over it. Only then are
   the staged files copied onto the live paths (server-side, within the bucket, each copy checked) and the
   metadata uploaded, and every documented query runs against the
   bucket. A failed build or gate leaves the live catalog as it was.
4. **commit**: `github-actions[bot]` commits `state/` and the changed tracked files to `main`, only after
   the bucket was published.
5. **report**: a failure opens or updates one "Scheduled sync failed" issue with recovery steps.

The paths of the current files do not carry the release, so a reader's URLs keep working across releases.
Earlier releases are not archived here: Climate TRACE keeps each one at its own prefix of its bucket, which
the `source-*` assets of each collection link, and on [Zenodo](https://zenodo.org/records/19952746). The
thumbnails are not re-rendered by the sync; they are world maps that a release barely changes.

Dispatch the workflow with `force` to rebuild every collection now, `only` to limit it to some collections
(refused across a release change, which rebuilds everything), or `dry_run` to probe only. [`docs-check.yml`](.github/workflows/docs-check.yml) runs weekly: every documented query and
claim check against the bucket, and the published JSON and docs compared with `main`.

## Upstream gaps

- Releases after v5.10.0 have no static sector packages, only an on-request download behind an email form.
- The data guide publishes no numeric uncertainty for the estimates, only qualitative confidence levels; the
  power sector's `other1` names an "Uncertainty methodology" code without a code list.
- `iso3_country` is GADM-derived, so the inventory's own country attribution cannot be redistributed.

## License

Data: CC BY 4.0, Climate TRACE, with the exclusions above. Cite "Climate TRACE (2026), Climate TRACE
Emissions Inventory v5.10.0, https://climatetrace.org [Date Accessed]". Tooling: see [LICENSE](LICENSE).
