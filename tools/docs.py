"""The README.md and AGENTS.md of each collection, from state/release.json.

Called by tools/stac.py. The collection docs are generated, not edited by
hand: they list the subsectors, styles and files of the release the state
records, so a new release rewrites them. The prose states no counts
measured from the data; it points at table:row_count and gives queries.
Every ```sql block runs in tests/test_queries.py, locally and against the
bucket.

The root catalog/README.md and catalog/AGENTS.md are hand-written, except
the column tables of the root README, which come from tools/schema.py.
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


def schema_fields(state: dict) -> dict:
    """Subsector -> what its fields mean, quoted from Climate TRACE's data
    schema (recorded by tools/build.py with the documents)."""
    return state.get("documents", {}).get("data-schema", {}).get("fields", {})


# Availability markers the data schema puts where a unit would go.
NOT_UNITS = {"n/a", "na", "field not included", "field_not_included", "license restricted"}


def with_units(text: str, units: str) -> str:
    """'text (units)', leaving out a unit that repeats the text or is an
    availability marker rather than a unit."""
    text, units = (text or "").strip(), (units or "").strip()
    if not units or units.lower() in NOT_UNITS or units.lower() == text.lower():
        return text
    return f"{text} ({units})" if text else units


def cell(text: str) -> str:
    return (text or "").replace("|", "/") or "n/a"


def subsector_table(sector: str, facts: dict, state: dict) -> list[str]:
    defs = schema_fields(state)
    lines = [
        "| Subsector | A source is | Located as | Activity | Capacity | Data |",
        "|---|---|---|---|---|---|",
    ]
    for s in sorted(facts["subsectors"]):
        f = facts["subsectors"][s]
        d = defs.get(s, {})
        fld = d.get("fields", {})
        what = fld.get("source_name", "")
        if d.get("assets"):
            what = f"{what} (`{'`, `'.join(d['assets'])}`)" if what else f"`{'`, `'.join(d['assets'])}`"
        lines.append(
            f"| [{s}]({cd.BROWSER}/{sector}/{s}/{s}.json) | {cell(what)} | {located(f)} | "
            f"{cell(with_units(fld.get('activity', ''), fld.get('activity_units', '')))} | "
            f"{cell(with_units(fld.get('capacity', ''), fld.get('capacity_units', '')))} | "
            f"[{s}.parquet]({https(f'{sector}/{s}/{s}.parquet')}) |")
    return lines


def field_notes(facts: dict, state: dict) -> list[str]:
    """One bullet per subsector: its source types, emissions factor,
    capacity factor and other fields, as the data schema names them."""
    defs = schema_fields(state)
    out = []
    for s in sorted(facts["subsectors"]):
        d = defs.get(s, {})
        fld = d.get("fields", {})
        parts = []
        if fld.get("source_type"):
            parts.append(f"`source_type`: {fld['source_type']}")
        if fld.get("emissions_factor"):
            parts.append(f"`emissions_factor`: {fld['emissions_factor']}")
        if fld.get("capacity_factor"):
            parts.append(f"`capacity_factor`: {with_units(fld['capacity_factor'], fld.get('capacity_factor_units', ''))}")
        parts += [f"`{n}`: {label}" for n, label in other_fields(facts["subsectors"][s], d)]
        gran = facts["subsectors"][s].get("temporal_granularity")
        if gran:
            parts.append(f"time step: {', '.join(gran) if isinstance(gran, list) else gran}")
        if parts:
            out.append(f"- **{s}**: " + "; ".join(parts) + ".")
    return out


def other_fields(sub_facts: dict, d: dict) -> list[tuple[str, str]]:
    """(field, label) for each other<n> of a subsector. The data's own
    other<n>_def (measured into climatetrace:other_fields) names the field;
    the data schema adds its unit where it names the same field, and is
    quoted as disagreeing where it names another. A field only the schema
    lists is left out: the data does not carry it."""
    def norm(text: str) -> str:
        return " ".join(text.split()).lower()

    schema_by_field = {n: (name, unit) for n, name, unit in d.get("other", [])}
    out = []
    for field, names in sorted(sub_facts.get("other_fields", {}).items(), key=lambda kv: int(kv[0][5:])):
        label = " / ".join(" ".join(n.split()) for n in names)
        sname, unit = schema_by_field.get(field, ("", ""))
        if sname and norm(sname) in (norm(n) for n in names):
            label = with_units(label, unit)
        elif sname and norm(sname) not in NOT_UNITS:
            label += f" (the data schema lists `{field}` as \"{sname}\")"
        out.append((field, label))
    return out


def unlocated_query(sector: str) -> list[str]:
    return [
        "```sql",
        "INSTALL httpfs; LOAD httpfs;",
        "SELECT subsector, count(*) AS sources, count(*) FILTER (WHERE geometry IS NULL) AS without_location",
        f"FROM read_parquet('{https(f'{sector}/{sector}-sources.parquet')}')",
        "GROUP BY 1 ORDER BY 1;",
        "```",
    ]


def sector_readme(sector: str, facts: dict, state: dict, specs: list[dict]) -> str:
    version = state["version"]
    year = facts["summary_year"]
    name, scope = cd.SECTOR_TEXT[sector]
    title = f"{name}: Climate TRACE emissions by source"
    sub = largest_subsector(facts)
    lic_extra = cd.THIRD_PARTY.get(sector, [])
    unc = uncertainty_fields(facts)
    subs = sorted(facts["subsectors"])
    gadm_subs = [s for s in subs if facts["subsectors"][s].get("geometry_ref_kinds", {}).get("gadm")]
    lines = [
        f"# {title}",
        "",
        nav(f"{sector}/collection.json"),
        "",
        f"The {name.lower()} sector of the [Climate TRACE]({cd.HOME}) emissions inventory, release {version}. "
        f"{scope} Climate TRACE models each source's emissions from satellite and other remote sensing, "
        "machine learning and public data. This collection converts its CSV sector package to GeoParquet and "
        "vector tiles. Read [AGENTS.md](./AGENTS.md) before you query.",
        "",
        "## Subsectors",
        "",
        "One item per subsector, each with one GeoParquet file of every source, time step and gas, with the "
        "confidence levels joined on (row counts in `table:row_count`). What a source, its activity and its "
        "capacity are, as Climate TRACE's data schema (the `data-schema` asset) defines them for this release's "
        "downloads:",
        "",
        *subsector_table(sector, facts, state),
        "",
        f"[`{sector}-sources.parquet`]({https(f'{sector}/{sector}-sources.parquet')}) has one row per source of "
        f"every subsector with its total of each gas over {year}, the latest calendar year in which this "
        "sector's co2e_100yr rows cover all twelve months (`climatetrace:summary_year`). The vector tiles "
        f"[`{sector}.pmtiles`]({https(f'{sector}/{sector}.pmtiles')}) (layer `sources`) draw its rows that have "
        "a location. Sources without coordinates, by subsector:",
        "",
        *unlocated_query(sector),
        "",
        "## Fields that differ by subsector",
        "",
        "The columns are the same in every sector ([column reference](../README.md#columns)); what `source_type`, "
        "`activity`, `capacity`, `emissions_factor` and `other1` to `other10` hold differs by subsector. "
        "`source_type`, `emissions_factor` and `capacity_factor` are quoted from the data schema; the names of "
        "the other fields are the ones this release's rows carry in `other<n>_def`, with the schema's unit "
        "where it names the same field and its own name quoted where it names another:",
        "",
        *field_notes(facts, state),
        "",
        "Units, gases, the confidence levels and what Climate TRACE says about uncertainty are the same for every "
        "sector: see the [catalog README](../README.md#units-confidence-and-uncertainty). "
        + (("In this sector, uncertainty appears in an other field: " + "; ".join(unc) + ".")
           if unc else "No subsector of this sector has an other field about uncertainty."),
        "",
        "## Licence",
        "",
        f"[CC BY 4.0]({cd.CC_BY}) under the Climate TRACE [terms]({cd.TERMS}), with the fields every sector "
        "drops for licence reasons listed in the [catalog README](../README.md#licence-and-what-was-removed)."
        + (f" In this sector that includes the GADM region names of {', '.join(f'`{s}`' for s in gadm_subs)}, "
           "whose `source_name` is NULL." if gadm_subs else ""),
    ]
    if lic_extra:
        lines.append("")
        lines.append("Climate TRACE reproduces some source-level estimates in this sector from third parties, "
                     "whose own terms allow redistribution with attribution, so the collection `license` is "
                     "`other` with a link for each:")
        lines.append("")
        lines += [f"- [{t}]({h})" for t, h in lic_extra]
    lines += [
        "",
        f"> {cd.citation(version)}. Converted to GeoParquet by Portolan Mirrors ({cd.HOSTING}).",
        "",
        "## Quick start",
        "",
        f"The ten biggest emitters of {year} in this sector (DuckDB):",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs;",
        "SELECT source_name, subsector, ne_country, round(co2e_100yr) AS t_co2e_100yr, confidence_co2e_100yr",
        f"FROM read_parquet('{https(f'{sector}/{sector}-sources.parquet')}')",
        "ORDER BY co2e_100yr DESC NULLS LAST",
        "LIMIT 10;",
        "```",
        "",
        f"Yearly totals by gas for {sub} in the United States, with the months each year covers (a release's "
        "last year may be partial; fewer than 12 months means incomplete coverage):",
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
        "Circles over the vector tiles; the browser shows no legend for circle layers, so the classes are in "
        "each description.",
        "",
        "| Style | What it shows |",
        "|---|---|",
    ]
    for spec in specs:
        lines.append(f"| [{spec['name']}](./styles/{spec['name']}.json){' (default)' if spec.get('default') else ''}"
                     f" | {spec['description']} |")
    lines += [
        "",
        "## Provenance",
        "",
        f"Converted from `{ct.SECTORS[sector]}.zip` of release {version}, one package per gas at "
        f"`{ct.BASE_URL}/{version}/sector_packages/<gas>/{ct.SECTORS[sector]}.zip` (the `source-*` assets, with "
        "size and checksum). No value is changed; the conversion is described in the "
        f"[catalog README](../README.md#provenance) and done by [`tools/build.py`]({cd.REPO}/blob/main/tools/build.py). "
        f"Methodology per subsector: [Climate TRACE methodology documents]({cd.METHODOLOGY}).",
        "",
    ]
    return "\n".join(lines)


def sector_agents(sector: str, facts: dict, state: dict) -> str:
    version = state["version"]
    year = facts["summary_year"]
    name = cd.SECTOR_TEXT[sector][0]
    sub = largest_subsector(facts)
    subs = sorted(facts["subsectors"])
    kinds = {s: facts["subsectors"][s].get("geometry_ref_kinds", {}) for s in subs}
    gadm_subs = [s for s in subs if kinds[s].get("gadm")]
    city_subs = [s for s in subs if kinds[s].get("ghs-fua")]
    point_subs = [s for s in subs if kinds[s].get("none") or kinds[s].get("other")]
    defs = schema_fields(state)
    lines = [
        f"# {name} (Climate TRACE {version}): agent guide",
        "",
        "Claims here are quoted from Climate TRACE's data guide and data schema (the `about-the-data` and "
        "`data-schema` assets) or checked by the query beside them. The traps every sector shares (filter on "
        "`gas`, no `iso3_country`, negative and NULL values) are in the [catalog AGENTS.md](../AGENTS.md).",
        "",
        "## Files",
        "",
        f"- `{cd.PUBLIC_BASE}/{sector}/<subsector>/<subsector>.parquet` for "
        f"{', '.join(f'`{s}`' for s in subs)}. One schema across them, so a list reads as one table.",
        f"- `{cd.PUBLIC_BASE}/{sector}/{sector}-sources.parquet`: one row per `source_id`, totals for "
        f"`summary_year` ({year} here).",
        f"- `{cd.PUBLIC_BASE}/{sector}/items.parquet`: the items as stac-geoparquet.",
        "",
        "<!-- claim: SELECT source_id, start_time, count(*) FROM read_parquet('"
        + https(f"{sector}/{sub}/{sub}.parquet")
        + "') GROUP BY ALL HAVING count(*) <> count(DISTINCT gas) LIMIT 5 -->",
        f"Rows per gas and the time span of `{sub}`; the key is `(source_id, start_time, gas)`:",
        "",
        "```sql",
        "INSTALL httpfs; LOAD httpfs;",
        "SELECT gas, count(*) AS rows, count(DISTINCT source_id) AS sources, min(start_time), max(end_time)",
        f"FROM read_parquet('{https(f'{sector}/{sub}/{sub}.parquet')}')",
        "GROUP BY gas ORDER BY gas;",
        "```",
        "",
        "## How each subsector locates its sources",
        "",
    ]
    if point_subs:
        lines.append(f"- Points of individual sources: {', '.join(f'`{s}`' for s in point_subs)}.")
    if gadm_subs:
        lines.append(f"- GADM 4.1 areas (`geometry_ref` = `gadm_<GID>`, `geometry` the centroid, `source_name` "
                     f"NULL because the names are GADM's): {', '.join(f'`{s}`' for s in gadm_subs)}. This mirror "
                     "has no GADM polygons (GADM licence).")
        lines.append("<!-- claim: SELECT source_id FROM read_parquet('"
                     + https(f"{sector}/{gadm_subs[0]}/{gadm_subs[0]}.parquet")
                     + "') WHERE geometry_ref LIKE 'gadm%' AND source_name IS NOT NULL LIMIT 5 -->")
    if city_subs:
        lines.append(f"- Urban areas (`geometry_ref` = `ghs-fua_<id>`), whose polygons are in "
                     f"[city-boundaries](../city-boundaries/AGENTS.md): {', '.join(f'`{s}`' for s in city_subs)}.")
    lines += [
        "- A source without coordinates has a NULL `geometry` (and NULL `bbox` members), so the tiles and any "
        "bounding-box filter leave it out. Count them (`geometry IS NULL`) before a spatial analysis:",
        "",
        *unlocated_query(sector),
        "",
        "## What the subsector-specific fields mean",
        "",
        "`other1` to `other10` are text. Each row's `other<n>_def` names its field; the names below are the "
        "ones this release's rows carry, with the data schema's unit where it names the same field. Cast after "
        "checking:",
        "",
    ]
    for s in subs:
        others = other_fields(facts["subsectors"][s], defs.get(s, {}))
        if others:
            lines.append(f"- `{s}`: " + "; ".join(f"`{n}` = {label}" for n, label in others) + ".")
    unc = uncertainty_fields(facts)
    if unc:
        lines.append("")
        lines.append("Uncertainty: Climate TRACE publishes no numeric uncertainty; in this sector it names an "
                     "uncertainty field: " + "; ".join(unc) + ".")
    lines += [
        "",
        "## Recipes",
        "",
        f"Monthly co2e_100yr in {year} of the ten biggest `{sub}` sources, joining the sources file to the "
        "subsector file on `source_id`:",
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
        "Located sources inside a bounding box (Europe), so DuckDB skips row groups by the bbox column:",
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


COLUMNS_BEGIN, COLUMNS_END = "<!-- columns:begin -->", "<!-- columns:end -->"


def root_columns() -> str:
    return "\n".join([
        COLUMNS_BEGIN,
        "",
        "### Subsector files",
        "",
        table(schema.EMISSIONS_COLUMNS),
        "",
        "### Sources files (`<sector>-sources.parquet`)",
        "",
        table(schema.SOURCES_COLUMNS),
        "",
        COLUMNS_END,
    ])


def write_root_columns(catalog: Path) -> None:
    """The column tables of the otherwise hand-written root README, between
    its markers, from tools/schema.py."""
    path = catalog / "README.md"
    text = path.read_text()
    a, b = text.index(COLUMNS_BEGIN), text.index(COLUMNS_END) + len(COLUMNS_END)
    write_text(path, text[:a] + root_columns() + text[b:])


def write_docs(catalog: Path, state: dict, specs_by_sector: dict[str, list[dict]]) -> None:
    write_root_columns(catalog)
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
