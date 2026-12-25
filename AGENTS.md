# AGENTS.md: climate-trace repository

The git-backed Portolan catalog that mirrors the [Climate TRACE](https://climatetrace.org) emissions
inventory as GeoParquet and PMTiles at `https://data.source.coop/portolan-mirrors/climate-trace/`. Read
[README.md](README.md) first: it has the layout, the rebuild, publishing and the sync.

Use conventional commits. Every commit passes `roborev review <sha> --wait` before it is pushed. Org norms:
[portolan-ops](https://github.com/portolan-sdi/portolan-ops/blob/main/norms/repos.md).

## The publish boundary

`catalog/` is the published catalog. Everything in it is published by `tools/publish.py`, including the
files the tools generate there and git ignores (subsector GeoParquet, sources files, `items.parquet`,
PMTiles). Nothing outside it is ever published. Do not add a path outside `publish_dir` to
`tools/publish.py`.

## Generated files: edit the generator

- Collection, item and catalog JSON, styles, `items.parquet`, and the collection `README.md` and
  `AGENTS.md`: `tools/stac.py`, from `state/release.json`, `tools/catalog_def.py` (titles, providers,
  links), `tools/schema.py` (columns), `tools/styles.py` and `tools/docs.py`. CI reruns it and fails on a
  diff, so a hand edit to generated output cannot merge.
- Data and `state/release.json`: `tools/build.py`, which reads the upstream packages; `tools/ct.py` knows
  their shape and the licence exclusions.
- Thumbnails: `tools/thumbnail.sh`.

The root `catalog/README.md` and `catalog/AGENTS.md` are hand-written. They state no counts measured from
the data; `tests/test_docs.py` enforces that.

## Licence exclusions are not optional

The Climate TRACE terms exclude third-party data from CC BY 4.0. `tools/ct.py` drops `iso3_country` and
the GADM-derived `source_name`, never reads the `_ownership` CSVs, and `tools/build.py` never reads the
GADM layer of `geometries.gpkg`. Do not add any of them back. See the README section "Licence and what was
removed".

## Data never enters git

Never commit a GeoParquet or PMTiles file. Never edit a value from Climate TRACE: the build types the
columns and fails when a CSV changes shape.

## Published agent guides

Every claim in a `catalog/**/AGENTS.md` is quoted from Climate TRACE's documentation or measured from the
data, and every query in one runs. `tests/test_queries.py` runs each SQL block and each `<!-- claim: -->`
check locally; the sync and the weekly docs check run them against the bucket.

## The conformance allow-list

`ACCEPTED` in `tests/test_conformance.py` is empty. Never add an entry without a matching row in
`docs/conformance.md` giving the rule, where it fires, why it is accepted, and the issue tracking its
removal.

## Upstream etiquette

The sync makes a few anonymous LIST requests a week and downloads only the packages of a collection that
changed. Send the `User-Agent` in `tools/sync.py`. Never use the on-request download form on
climatetrace.org from automation: it asks for an email address.

## The links back to this repository

`catalog/catalog.json` carries absolute `vcs` and `issues` links to
<https://github.com/portolan-mirrors/climate-trace>. Keep them absolute.
