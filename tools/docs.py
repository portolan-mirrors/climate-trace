"""The README.md and AGENTS.md of each collection, from state/release.json.

Called by tools/stac.py. The collection docs are generated, not edited by
hand: they list the subsectors, styles and files of the release the state
records, so a new release rewrites them. The prose states no counts
measured from the data; it points at table:row_count and gives queries.
Every ```sql block runs in tests/test_queries.py, locally and against the
bucket.

The root catalog/README.md and catalog/AGENTS.md are hand-written.
"""
from __future__ import annotations

from pathlib import Path

import catalog_def as cd
import ct
import schema

GAS_LIST = ", ".join(f"`{g}`" for g in ct.GASES)


def nav(json_path: str) -> str:
    return (f"[Open in data browser]({cd.BROWSER}/{json_path}) · [Source repository]({cd.REPO}) · "
            f"[Report a problem]({cd.REPO}/issues) · [Hosting repository]({cd.HOSTING})")


def table(cols: list[tuple[str, str, str]]) -> str:
    rows = ["| Column | Type | Meaning |", "|---|---|---|"]
    for name, kind, desc in cols:
        meaning = desc.replace("|", "/").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        rows.append(f"| `{name}` | {kind} | {meaning} |")
    return "\n".join(rows)


def https(path: str) -> str:
    return f"{cd.PUBLIC_BASE}/{path}"


def largest_subsector(facts: dict) -> str:
    """The subsector with the most sources that each have a point of their
    own, else the one with the most sources: the best first example."""
    subs = facts["subsectors"]
    return max(subs, key=lambda s: (subs[s].get("geometry_ref_kinds", {}).get("none", 0)
                                    + subs[s].get("geometry_ref_kinds", {}).get("other", 0), subs[s]["sources"], s))


def located(f: dict) -> str:
    kinds = f.get("geometry_ref_kinds", {})
    parts = []
    if kinds.get("none") or kinds.get("other"):
        parts.append("individual sources")
    if kinds.get("gadm"):
        parts.append("GADM areas")
    if kinds.get("ghs-fua"):
        parts.append("urban areas")
    return ", ".join(parts) or "n/a"


def uncertainty_fields(facts: dict) -> list[str]:
    out = []
    for sub, f in sorted(facts["subsectors"].items()):
        for field, defs in sorted(f["other_fields"].items(), key=lambda kv: int(kv[0][5:])):
            if any("ncertain" in d for d in defs):
                out.append(f"`{field}` in {sub} ({'; '.join(defs)})")
    return out


def sector_readme(sector: str, facts: dict, state: dict, specs: list[dict]) -> str:
    version = state["version"]
    year = facts["summary_year"]
    name, scope = cd.SECTOR_TEXT[sector]
    title = f"{name}: Climate TRACE emissions by source"
    sub = largest_subsector(facts)
    lic_extra = cd.THIRD_PARTY.get(sector, [])
    unc = uncertainty_fields(facts)
    lines = [
        f"# {title}",
        "",
        nav(f"{sector}/collection.json"),
        "",
        f"The {name.lower()} sector of the [Climate TRACE]({cd.HOME}) emissions inventory, release {version}. "
        f"{scope} Climate TRACE models each source's emissions from satellite and other remote sensing, "
        "machine learning and public data, and publishes them as CSV sector packages. This collection converts "
        "those packages to GeoParquet and vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.",
        "",
        "## What is in it",
        "",
        "One item per subsector. Each item has one GeoParquet file with one row per source, time step and gas, "
        "for every gas below, with the confidence levels joined on. The row counts are in `table:row_count` on "
        "each item and on the collection.",
        "",
        "| Subsector | Located as | Data |",
        "|---|---|---|",
    ]
    for s in sorted(facts["subsectors"]):
        f = facts["subsectors"][s]
        lines.append(f"| [{s}]({cd.BROWSER}/{sector}/{s}/{s}.json) | {located(f)} | "
                     f"[{s}.parquet]({https(f'{sector}/{s}/{s}.parquet')}) |")
    lines += [
        "",
        f"The collection also has [`{sector}-sources.parquet`]({https(f'{sector}/{sector}-sources.parquet')}): "
        f"one row per source of every subsector, with its total of each gas over {year}. That is the latest "
        "calendar year in which this sector's co2e_100yr rows cover all twelve months, recorded as "
        f"`climatetrace:summary_year`. The vector tiles [`{sector}.pmtiles`]({https(f'{sector}/{sector}.pmtiles')}) "
        "are drawn from it (layer `sources`). A source Climate TRACE publishes without coordinates has a NULL "
        "`geometry` and is in neither the tiles nor a bounding-box query; count them with "
        "`SELECT count(*) FILTER (WHERE geometry IS NULL) FROM read_parquet('...-sources.parquet')`.",
        "",
        "## Units, gases and confidence",
        "",
        f"- `emissions_quantity` is in metric tonnes of the gas named in `gas`: {GAS_LIST}.",
        "- `co2e_100yr` and `co2e_20yr` combine CO2, CH4 and N2O as CO2-equivalents with the IPCC Sixth "
        "Assessment Report (AR6) global warming potentials over 100 and 20 years. Their unit is tonnes of "
        "CO2-equivalent. Do not add them to the single-gas rows: that counts the same emissions twice.",
        "- Each source has one row per time step per gas. Most subsectors report months; "
        "`temporal_granularity` says which, and `start_time` and `end_time` bound the step (UTC).",
        "- A zero means the gas is not emitted; NULL means Climate TRACE has no estimate yet. A negative value is "
        "a net removal (for example forest regrowth).",
        "- `confidence_*` columns are Climate TRACE's qualitative confidence in each value: very high, high, "
        "medium, low or very low. They come from the `_confidence` CSV of each subsector, joined on "
        "`source_id`, `start_time` and `gas`. `confidence_emissions_quantity` grades `emissions_quantity`.",
        "- Climate TRACE publishes no numeric uncertainty (no error bars or ranges) in these files. "
        + (("Where a subsector documents how it treats uncertainty, it does so in an other field: "
            + "; ".join(unc) + ".") if unc else
           "No subsector of this sector has an other field about uncertainty."),
        "- `activity`, `capacity` and `emissions_factor` carry their own unit columns. `emissions_factor` differs "
        "by gas.",
        "- `other1` to `other10` hold extra fields whose meaning changes by subsector; `other1_def` to "
        "`other10_def` name them, and `climatetrace:other_fields` on each item lists the names.",
        "",
        "## Licence and what was removed",
        "",
        f"Climate TRACE data is under [CC BY 4.0]({cd.CC_BY}), with exceptions listed in the [terms]({cd.TERMS}) "
        "and in the data guide (`about-the-data` asset). This mirror applies them as follows:",
        "",
        "- `iso3_country` is dropped. Climate TRACE takes its country codes, names and boundaries from GADM 4.1, "
        f"and the [GADM licence]({cd.GADM_LICENSE}) does not allow redistribution. `ne_adm0_a3` and "
        f"`ne_country` give the [Natural Earth]({cd.NATURAL_EARTH}) country (public domain) of each source point "
        "instead.",
        "- `source_name` is NULL for sources aggregated to a GADM area (`geometry_ref` starting with `gadm_`), "
        "because those names are GADM region names. `geometry_ref` itself is kept: it is the join key to "
        "Climate TRACE's own geometries download.",
        "- The `_ownership` CSV files are not mirrored. They hold Global Energy Monitor ownership data, which the "
        "terms exclude from CC BY 4.0.",
        "- The `_country_emissions` CSV files are not mirrored. They are keyed by the GADM country code, and "
        "several are reproduced from EDGAR, FAOSTAT or CEDS.",
    ]
    if lic_extra:
        lines.append("- Climate TRACE reproduces some source-level estimates in this sector directly from "
                     "third parties, whose own terms allow redistribution with attribution. The collection "
                     "`license` is therefore `other`, with a license link for each:")
        lines += [f"  - [{t}]({h})" for t, h in lic_extra]
    lines += [
        "",
        "Attribute Climate TRACE when you use the data, and say that this copy was converted:",
        "",
        f"> {cd.citation(version)}. Converted to GeoParquet by Portolan Mirrors ({cd.HOSTING}).",
        "",
        "## Quick start",
        "",
        f"The ten biggest emitters of {year} in this sector, from the sources file (DuckDB):",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs;",
        "SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr",
        f"FROM read_parquet('{https(f'{sector}/{sector}-sources.parquet')}')",
        "ORDER BY co2e_100yr DESC NULLS LAST",
        "LIMIT 10;",
        "```",
        "",
        f"Yearly totals by gas for {sub}, for the sources in the United States, with the number of months each "
        "year covers (the last year of a release is partial):",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs;",
        "SELECT year(start_time) AS year, gas, count(DISTINCT month(start_time)) AS months,",
        "       round(sum(emissions_quantity)) AS tonnes",
        f"FROM read_parquet('{https(f'{sector}/{sub}/{sub}.parquet')}')",
        "WHERE ne_adm0_a3 = 'USA'",
        "GROUP BY ALL",
        "ORDER BY year, gas;",
        "```",
        "",
        "## Styles",
        "",
        "Each style draws the vector tiles as circles. The data browser derives a legend only from fill layers, "
        "so these styles show no legend; the classes are in each style's description.",
        "",
        "| Style | What it shows |",
        "|---|---|",
    ]
    for spec in specs:
        lines.append(f"| [{spec['name']}](./styles/{spec['name']}.json){' (default)' if spec.get('default') else ''}"
                     f" | {spec['description']} |")
    lines += [
        "",
        "## Columns of the subsector files",
        "",
        table(schema.EMISSIONS_COLUMNS),
        "",
        f"## Columns of {sector}-sources.parquet",
        "",
        table(schema.SOURCES_COLUMNS),
        "",
        "## Provenance",
        "",
        f"Converted from the Climate TRACE {version} sector packages `{ct.SECTORS[sector]}.zip`, one per gas, at "
        f"`{ct.BASE_URL}/{version}/sector_packages/<gas>/{ct.SECTORS[sector]}.zip` (the `source-*` assets, with "
        "size and checksum). For each subsector, the emissions-sources CSV of each gas is joined to its "
        "confidence CSV, the five gases are stacked, the excluded fields are dropped, a point geometry is built "
        "from `lon` and `lat`, the Natural Earth country is attached, and the rows are ordered along a Hilbert "
        "curve, then by `source_id` and `start_time`. Each row group holds one stretch of the curve as one block "
        "per gas, so a bounding-box filter skips the row groups elsewhere. No value is changed. The build is "
        f"[`tools/build.py`]({cd.REPO}/blob/main/tools/build.py); "
        f"[README]({cd.REPO}#how-this-mirror-stays-current) explains the weekly sync.",
        "",
        f"Climate TRACE's methodology documents per subsector are in [methodology-documents]({cd.METHODOLOGY}). "
        f"Earlier releases are archived by Climate TRACE on [Zenodo]({cd.ZENODO}).",
        "",
    ]
    return "\n".join(lines)


def sector_agents(sector: str, facts: dict, state: dict) -> str:
    version = state["version"]
    year = facts["summary_year"]
    name = cd.SECTOR_TEXT[sector][0]
    sub = largest_subsector(facts)
    subs = sorted(facts["subsectors"])
    gadm_subs = [s for s in subs if facts["subsectors"][s].get("geometry_ref_kinds", {}).get("gadm")]
    lines = [
        f"# {name} (Climate TRACE {version}): agent guide",
        "",
        "Every claim here is quoted from Climate TRACE's data guide (the `about-the-data` asset) or measured from "
        "the data with the query beside it. Read the [README](./README.md) for the column table and the licence "
        "notes.",
        "",
        "## Files",
        "",
        f"- Subsector files, one per item: `{cd.PUBLIC_BASE}/{sector}/<subsector>/<subsector>.parquet`, "
        f"subsectors {', '.join(f'`{s}`' for s in subs)}. All share one schema (`table:columns` on the "
        "collection), so a list of them reads as one table.",
        f"- `{cd.PUBLIC_BASE}/{sector}/{sector}-sources.parquet`: one row per `source_id`, with totals for "
        f"`summary_year` ({year} in this release).",
        "- `items.parquet`: the items as stac-geoparquet, with each file's href, size and row count.",
        f"- S3 (no credentials): `{cd.S3_BASE}/{sector}/...` with `SET s3_region = 'us-west-2'` and "
        "`SET s3_url_style = 'path'` in DuckDB.",
        "",
        "## The table is long: filter on gas",
        "",
        f"Each source has one row per time step for each of {GAS_LIST}. `co2e_100yr` and `co2e_20yr` already "
        "include the three single gases. Always filter `gas` before `sum(emissions_quantity)`; summing every row "
        "adds tonnes of different gases to tonnes of CO2-equivalent and counts every tonne of CO2 three times.",
        "",
        "<!-- claim: SELECT source_id, start_time, count(*) FROM read_parquet('"
        + https(f"{sector}/{sub}/{sub}.parquet")
        + "') GROUP BY ALL HAVING count(*) <> count(DISTINCT gas) LIMIT 5 -->",
        "The key of a row is `(source_id, start_time, gas)`:",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs;",
        "SELECT gas, count(*) AS rows, count(DISTINCT source_id) AS sources, min(start_time), max(end_time)",
        f"FROM read_parquet('{https(f'{sector}/{sub}/{sub}.parquet')}')",
        "GROUP BY gas ORDER BY gas;",
        "```",
        "",
        "## Joins",
        "",
        "- Subsector file to sources file: `source_id`.",
        "- Item to file: the item id is the subsector name, and `subsector` holds it in both files.",
        "- `geometry_ref` = `ghs-fua_<id>` joins to the [city-boundaries](../city-boundaries/AGENTS.md) "
        "collection for the urban-area polygon. `gadm_<GID>` names a GADM 4.1 area whose polygon this mirror "
        "does not carry (GADM licence); `geometry` holds its centroid.",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs;",
        "SELECT s.subsector, count(*) AS sources, round(sum(s.co2e_100yr)) AS t_co2e_100yr",
        f"FROM read_parquet('{https(f'{sector}/{sector}-sources.parquet')}') s",
        "GROUP BY 1 ORDER BY 3 DESC NULLS LAST;",
        "```",
        "",
        "## Quirks",
        "",
        "- Geometry is a point, OGC:CRS84. For an aggregated source (a district, an urban area) it is the "
        "centroid of the area, per the data guide.",
        "- Country: use `ne_adm0_a3` (Natural Earth, derived by this mirror). Climate TRACE's `iso3_country` is "
        "not in these files. A source in the open sea has no country.",
    ]
    if gadm_subs:
        lines.append(f"- `source_name` is NULL for every source aggregated to a GADM area (subsectors "
                     f"{', '.join(f'`{s}`' for s in gadm_subs)}): the names are GADM's and are not mirrored. "
                     "Identify those sources by `source_id` or `geometry_ref`.")
        lines.append("<!-- claim: SELECT source_id FROM read_parquet('"
                     + https(f"{sector}/{gadm_subs[0]}/{gadm_subs[0]}.parquet")
                     + "') WHERE geometry_ref LIKE 'gadm%' AND source_name IS NOT NULL LIMIT 5 -->")
    lines += [
        "- `other1` to `other10` are text; cast them after you check `other<n>_def` for the subsector.",
        "- `emissions_quantity` can be negative (net removals) and NULL (not yet estimated). The style breaks "
        "skip both; the biggest-emitter queries sort NULLs last but do not drop negative totals.",
        "- The sources file sums `summary_year` only. For other years, aggregate the subsector files.",
        "- A new Climate TRACE release can revise every past month. Compare releases by `version` on the "
        "collection, not by date.",
        "",
        "## Recipes",
        "",
        "Monthly co2e_100yr of the ten biggest sources in one subsector, from the sources file and the subsector "
        "file:",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs;",
        "WITH top AS (",
        "  SELECT source_id",
        f"  FROM read_parquet('{https(f'{sector}/{sector}-sources.parquet')}')",
        f"  WHERE subsector = '{sub}'",
        "  ORDER BY co2e_100yr DESC NULLS LAST LIMIT 10)",
        "SELECT e.source_id, e.start_time, e.emissions_quantity, e.confidence_emissions_quantity",
        f"FROM read_parquet('{https(f'{sector}/{sub}/{sub}.parquet')}') e",
        "JOIN top USING (source_id)",
        f"WHERE e.gas = 'co2e_100yr' AND year(e.start_time) = {year}",
        "ORDER BY e.source_id, e.start_time;",
        "```",
        "",
        "Sources inside a bounding box (here Europe), using the bbox covering column so DuckDB skips row groups:",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;",
        "SELECT source_id, source_name, subsector, co2e_100yr, ST_AsText(geometry) AS wkt",
        f"FROM read_parquet('{https(f'{sector}/{sector}-sources.parquet')}')",
        "WHERE bbox.xmin >= -25 AND bbox.xmax <= 45 AND bbox.ymin >= 34 AND bbox.ymax <= 72",
        "ORDER BY co2e_100yr DESC NULLS LAST LIMIT 20;",
        "```",
        "",
    ]
    return "\n".join(lines)


def city_readme(state: dict) -> str:
    version = state["version"]
    return "\n".join([
        f"# {cd.CITY['title']}",
        "",
        nav("city-boundaries/collection.json"),
        "",
        cd.CITY["description"],
        "",
        "## Files",
        "",
        f"- [`city-boundaries.parquet`]({https('city-boundaries/city-boundaries.parquet')}): GeoParquet, one "
        "row per functional urban area. The row count is `table:row_count` on the collection.",
        f"- [`city-boundaries.pmtiles`]({https('city-boundaries/city-boundaries.pmtiles')}): vector tiles, "
        "layer `cities`.",
        "",
        "## Licence",
        "",
        f"The boundaries are the [GHSL Functional Urban Areas 2019]({cd.GHSL_FUA}) of the European Commission "
        "Joint Research Centre, CC BY 4.0, as Climate TRACE ships them in `geometries.gpkg` "
        f"({version}). Climate TRACE's `iso3_country` column is dropped, as in the sector collections, because "
        "Climate TRACE takes country codes from GADM. The `gadm_aggregation_boundaries` layer of the same "
        f"GeoPackage is not mirrored: it is GADM 4.1, whose [licence]({cd.GADM_LICENSE}) does not allow "
        "redistribution.",
        "",
        "Cite both: European Commission, Joint Research Centre, GHSL Functional Urban Areas (2019); and "
        f"{cd.citation(version)}.",
        "",
        "## Quick start",
        "",
        "Road-transport emissions of the ten biggest-emitting urban areas, as polygons:",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;",
        "SELECT c.name, round(s.co2e_100yr) AS t_co2e_100yr, ST_Area_Spheroid(c.geometry) / 1e6 AS km2, c.geometry",
        f"FROM read_parquet('{https('transportation/transportation-sources.parquet')}') s",
        f"JOIN read_parquet('{https('city-boundaries/city-boundaries.parquet')}') c USING (geometry_ref)",
        "WHERE s.subsector = 'road-transportation'",
        "ORDER BY s.co2e_100yr DESC NULLS LAST LIMIT 10;",
        "```",
        "",
        "## Columns",
        "",
        table(schema.CITY_COLUMNS),
        "",
        "## Styles",
        "",
        "| Style | What it shows |",
        "|---|---|",
        "| [boundaries](./styles/boundaries.json) (default) | Each functional urban area as a translucent teal "
        "polygon with a darker outline. |",
        "",
    ])


def city_agents(state: dict) -> str:
    return "\n".join([
        "# City boundaries: agent guide",
        "",
        "Every claim here is quoted from Climate TRACE's data guide or measured from the data with the query "
        "beside it.",
        "",
        f"- One file: `{https('city-boundaries/city-boundaries.parquet')}`, one MultiPolygon per row, "
        "OGC:CRS84.",
        "- Key: `geometry_ref`, unique, `ghs-fua_<id>`. It is the `geometry_ref` of every city-aggregated "
        "source in the sector collections.",
        "<!-- claim: SELECT geometry_ref FROM read_parquet('"
        + https("city-boundaries/city-boundaries.parquet")
        + "') GROUP BY 1 HAVING count(*) > 1 LIMIT 5 -->",
        "- There is no country column: Climate TRACE's is GADM data. Derive one with a spatial join if you need it.",
        "",
        "Which sectors and subsectors point at urban areas, and how many sources each holds, across every "
        "sector's sources file:",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs;",
        "SELECT regexp_extract(filename, '([a-z-]+)-sources\\.parquet$', 1) AS sector, subsector, "
        "count(*) AS sources",
        "FROM read_parquet([",
        ",\n".join(f"  '{https(f'{sec}/{sec}-sources.parquet')}'" for sec in ct.SECTORS),
        "], filename = true, union_by_name = true)",
        "WHERE geometry_ref LIKE 'ghs-fua%'",
        "GROUP BY ALL ORDER BY 1, 2;",
        "```",
        "",
    ])


def write_docs(catalog: Path, state: dict, specs_by_sector: dict[str, list[dict]]) -> None:
    for sector, specs in specs_by_sector.items():
        facts = state["collections"][sector]
        write_text(catalog / sector / "README.md", sector_readme(sector, facts, state, specs))
        write_text(catalog / sector / "AGENTS.md", sector_agents(sector, facts, state))
    write_text(catalog / "city-boundaries" / "README.md", city_readme(state))
    write_text(catalog / "city-boundaries" / "AGENTS.md", city_agents(state))


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)
