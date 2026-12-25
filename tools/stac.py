#!/usr/bin/env python3
"""Write the STAC of the Climate TRACE mirror from state/release.json.

    python3 tools/stac.py

Reads no data files and downloads nothing: every count, extent, size and
checksum comes from the state that tools/build.py recorded. CI runs this
and fails when the tracked JSON differs, so a hand edit to generated
output cannot merge. It writes:

  catalog/catalog.json
  catalog/<sector>/collection.json, styles/*.json, items.parquet
  catalog/<sector>/<subsector>/<subsector>.json   (one item per subsector)
  catalog/city-boundaries/collection.json, styles/boundaries.json
  catalog/<collection>/README.md and AGENTS.md (tools/docs.py)

items.parquet is the one generated binary here. stac-geoparquet writes it
from the item JSON, so it is rebuilt without the data.
"""
from __future__ import annotations

import copy
import hashlib
import json
import posixpath
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import catalog_def as cd  # noqa: E402
import docs  # noqa: E402
import ct  # noqa: E402
import schema  # noqa: E402
import styles  # noqa: E402

ROOT = HERE.parent
CATALOG = ROOT / "catalog"
STATE = ROOT / "state" / "release.json"
PARQUET = "application/vnd.apache.parquet"
GEOJSON = "application/geo+json"
JSON_T = "application/json"


def write_json(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def sha256_file(path: Path) -> str:
    return "1220" + hashlib.sha256(path.read_bytes()).hexdigest()


def multihash(digest: str) -> str:
    """The state records sha256 digests as multihash already (ct.sha256_file);
    refuse anything else rather than guess."""
    if not (digest.startswith("1220") and len(digest) == 68):
        raise SystemExit(f"not a sha256 multihash: {digest}")
    return digest


def bbox_polygon(b: list[float]) -> dict:
    w, s, e, n = b
    if w == e and s == n:
        return {"type": "Point", "coordinates": [w, s]}
    if w == e or s == n:
        return {"type": "LineString", "coordinates": [[w, s], [e, n]]}
    return {"type": "Polygon", "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]}


def union_bbox(boxes: list[list[float]]) -> list[float]:
    boxes = [b for b in boxes if b]
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def sector_title(sector: str) -> str:
    return f"{cd.SECTOR_TEXT[sector][0]}: Climate TRACE emissions by source"


def subsector_title(sub: str) -> str:
    return sub.replace("-", " ").capitalize()


def make_item(sector: str, sub: str, facts: dict, state: dict, built: str) -> dict:
    version = state["version"]
    props = {
        "title": f"{subsector_title(sub)} ({cd.SECTOR_TEXT[sector][0].lower()} sector)",
        "description": (
            f"Every {sub} source of Climate TRACE {version}, one row per source, time step and gas "
            f"({', '.join(ct.GASES)}), joined to its confidence levels. Filter on gas before you sum "
            "emissions_quantity."),
        "datetime": None,
        "start_datetime": facts["start"],
        "end_datetime": facts["end"],
        "updated": built,
        "version": version,
        "climatetrace:subsector": sub,
        "climatetrace:source_count": facts["sources"],
        "climatetrace:temporal_granularity": facts["temporal_granularity"],
        "climatetrace:other_fields": facts["other_fields"],
        "table:row_count": facts["rows"],
        "license": item_license(sector, sub)[0],
        "table:primary_geometry": "geometry",
        "table:columns": schema.columns(schema.EMISSIONS_COLUMNS),
    }
    assets = {
        "data": {
            "href": f"./{sub}.parquet",
            "type": PARQUET,
            "roles": ["data"],
            "title": f"{subsector_title(sub)} emissions by source, month and gas (GeoParquet)",
            "description": ("GeoParquet 2.0, zstd. One row per source, time step and gas, ordered along a "
                            "Hilbert curve by source and month. Each row group holds one stretch of the curve, "
                            "one block per gas."),
            "file:size": facts["size"],
            "file:checksum": facts["checksum"],
            "table:row_count": facts["rows"],
        }
    }
    return {
        "type": "Feature",
        "stac_version": "1.1.0",
        "stac_extensions": [
            "https://stac-extensions.github.io/file/v2.1.0/schema.json",
            "https://stac-extensions.github.io/table/v1.2.0/schema.json",
            "https://stac-extensions.github.io/version/v1.2.0/schema.json",
        ],
        "id": sub,
        "collection": sector,
        "geometry": bbox_polygon(facts["bbox"]),
        "bbox": facts["bbox"],
        "properties": props,
        "links": [
            {"rel": "root", "href": "../../catalog.json", "type": JSON_T, "title": cd.CATALOG["title"]},
            {"rel": "parent", "href": "../collection.json", "type": JSON_T, "title": sector_title(sector)},
            {"rel": "collection", "href": "../collection.json", "type": JSON_T, "title": sector_title(sector)},
            *item_license(sector, sub)[1],
        ],
        "assets": assets,
    }


def absolute_hrefs(item: dict, json_rel: str) -> dict:
    """A copy of item whose relative hrefs are absolute, for items.parquet,
    which sits at the collection root rather than beside each item."""
    out = copy.deepcopy(item)
    base = posixpath.dirname(json_rel)
    for entry in [*out.get("links", []), *out.get("assets", {}).values()]:
        href = entry.get("href", "")
        if href and "://" not in href and not href.startswith(("#", "mailto:")):
            entry["href"] = cd.PUBLIC_BASE + "/" + posixpath.normpath(posixpath.join(base, href))
    return out


def write_items_parquet(items: list[dict], path: Path) -> None:
    import stac_geoparquet.arrow as sga

    table = sga.parse_stac_items_to_arrow(items).read_all()
    sga.to_parquet(table, path, compression="zstd")


def item_license(sector: str, sub: str) -> tuple[str, list[dict]]:
    """The collection's licence, third-party terms included, for a subsector
    that holds third-party estimates; else CC BY 4.0 under the Climate TRACE
    terms."""
    if sub in cd.THIRD_PARTY_SUBSECTORS.get(sector, []):
        return license_for(sector)
    return "CC-BY-4.0", list(cd.LICENSE_LINKS)


def license_for(sector: str) -> tuple[str, list[dict]]:
    """CC BY 4.0, or "other" where Climate TRACE reproduces third-party
    source-level estimates that keep their own (open) terms."""
    links = list(cd.LICENSE_LINKS)
    third = cd.THIRD_PARTY.get(sector, [])
    for title, href in third:
        links.append({"rel": "license", "href": href, "type": "text/html", "title": f"Third-party data: {title}"})
    return ("other" if third else "CC-BY-4.0"), links


def source_assets(sector: str, facts: dict, state: dict) -> dict:
    out = {}
    version = state["version"]
    for gas in ct.GASES:
        pkg = facts["packages"][gas]
        out[f"source-{gas.replace('_', '-')}"] = {
            "href": ct.package_url(version, gas, sector),
            "type": "application/zip",
            "roles": ["source"],
            "title": f"Climate TRACE {version} {ct.SECTORS[sector]}.zip, {gas} package",
            "description": (f"The sector package this collection's {gas} rows were converted from, at its original "
                            "location: CSV files of emissions sources, confidence, ownership (not mirrored) and "
                            "country totals (not mirrored)."),
            "file:size": pkg["size"],
            **({"file:checksum": multihash(pkg["sha256"])} if pkg.get("sha256") else {}),
        }
    return out


def document_assets(state: dict) -> dict:
    titles = {
        "about-the-data": ("application/pdf", "Climate TRACE data licensing, schema and citation guide",
                           "about_the_data.pdf: column definitions, the licence exceptions and the citations."),
        "data-schema": ("text/csv", "Climate TRACE detailed data schema",
                        "detailed_data_schema.csv: per subsector, what each column and other1..other10 holds."),
    }
    out = {}
    for key, doc in state["documents"].items():
        mtype, title, desc = titles[key]
        out[key] = {"href": doc["url"], "type": mtype, "roles": ["metadata"], "title": title,
                    "description": desc, "file:size": doc["size"], "file:checksum": multihash(doc["sha256"])}
    return out


def sources_asset(sector: str, facts: dict) -> dict:
    src = facts["sources"]
    year = facts["summary_year"]
    return {
        "href": f"./{sector}-sources.parquet",
        "type": PARQUET,
        "roles": ["data"],
        "title": f"{cd.SECTOR_TEXT[sector][0]} sources with their {year} totals (GeoParquet)",
        "description": (f"One row per source of every subsector in this collection, with its {year} total of "
                        "each gas, its subsector, name, type, capacity, Natural Earth country and point (NULL "
                        "for a source published without coordinates). Built by this mirror from the subsector "
                        "files; the vector tiles are drawn from its located rows."),
        "file:size": src["size"],
        "file:checksum": src["checksum"],
        "table:row_count": src["rows"],
        "table:primary_geometry": "geometry",
        "table:columns": schema.columns(schema.SOURCES_COLUMNS),
    }


def style_assets(directory: Path, specs: list[dict]) -> dict:
    out = {}
    for spec in specs:
        path = directory / "styles" / f"{spec['name']}.json"
        out[f"style-{spec['name']}"] = {
            "href": f"./styles/{spec['name']}.json",
            "type": "application/vnd.mapbox.style+json",
            "roles": ["style", "default"] if spec.get("default") else ["style"],
            "title": spec["title"],
            "description": spec["description"],
            "file:size": path.stat().st_size,
            "file:checksum": sha256_file(path),
        }
    return out


def thumbnail_asset(directory: Path, title: str) -> dict:
    """The thumbnail asset. Registered even before the first render, because
    tools/thumbnail.sh writes to the path the asset names; the size and
    checksum follow once the file exists."""
    thumb = directory / "thumbnail.png"
    asset = {
        "href": "./thumbnail.png", "type": "image/png", "roles": ["thumbnail"],
        "title": f"{title} in the default style",
        "description": "Rendered over a basemap by tools/thumbnail.sh.",
    }
    if thumb.exists():
        asset.update({"file:size": thumb.stat().st_size, "file:checksum": sha256_file(thumb)})
    return {"thumbnail": asset}


def tiles_link_and_asset(stem: str, title: str, tiles: dict) -> tuple[dict, dict]:
    """The rel:pmtiles link (PORTO-FMT-011) and the matching visual asset.

    Both name the same file. The asset is what a data browser draws, because
    browsers read assets, not links; its size and checksum are the published
    file's, from the state the build recorded.
    """
    href = f"./{stem}.pmtiles"
    link = {"rel": "pmtiles", "href": href, "type": "application/vnd.pmtiles", "title": title,
            "pmtiles:layers": [tiles["layer"]]}
    asset = {"pmtiles": {
        "href": href, "type": "application/vnd.pmtiles", "roles": ["visual"], "title": title,
        "description": "Vector tiles for the styles below; the default style draws them. Query the GeoParquet "
                       "for every column.",
        "file:size": tiles["size"], "file:checksum": tiles["checksum"],
        "pmtiles:layers": [tiles["layer"]],
    }}
    return link, asset


def common_links(rel_json: str, title: str) -> list[dict]:
    return [
        {"rel": "root", "href": "../catalog.json", "type": JSON_T, "title": cd.CATALOG["title"]},
        {"rel": "parent", "href": "../catalog.json", "type": JSON_T, "title": cd.CATALOG["title"]},
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown", "title": "Collection README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown", "title": "Collection agent guide"},
        *cd.nav_links(rel_json),
    ]


def make_collection(sector: str, facts: dict, state: dict, items: list[dict], mirror: Path,
                    specs: list[dict]) -> dict:
    version = state["version"]
    year = facts["summary_year"]
    subs = facts["subsectors"]
    lic, lic_links = license_for(sector)
    name, scope = cd.SECTOR_TEXT[sector]
    description = (
        f"Climate TRACE {name.lower()} sector. {scope} One item per subsector, each with one GeoParquet file of "
        "every source, month and gas: CO2, CH4, N2O and their CO2-equivalents with IPCC AR6 global warming "
        "potentials over 100 years (co2e_100yr) and 20 years (co2e_20yr), in tonnes, with Climate TRACE's "
        "confidence level for each value. The collection also has one row per source with its totals for "
        "the latest full year (climatetrace:summary_year), as GeoParquet, and vector tiles of the located ones. Climate TRACE's "
        "iso3_country column, the names of GADM-aggregated sources and the ownership files are not mirrored; "
        "ne_adm0_a3 gives a Natural Earth country instead. See [README](README.md) and [AGENTS.md](AGENTS.md)."
    )
    tiles_link, tiles_asset = tiles_link_and_asset(
        sector, f"{name} sources with a location, with their {year} totals (vector tiles)", facts["tiles"])
    assets = {
        "items": {
            "href": "./items.parquet", "type": PARQUET, "roles": ["collection-mirror"],
            "title": "Every subsector item as stac-geoparquet",
            "description": "One row per subsector item. Rebuilt by tools/stac.py from the item JSON, which stays "
                           "normative.",
            "file:size": mirror.stat().st_size, "file:checksum": sha256_file(mirror),
        },
        "sources": sources_asset(sector, facts),
        **tiles_asset,
        **thumbnail_asset(CATALOG / sector, sector_title(sector)),
        **style_assets(CATALOG / sector, specs),
        **source_assets(sector, facts, state),
        **document_assets(state),
    }
    links = [
        *common_links(f"{sector}/collection.json", sector_title(sector)),
        *lic_links,
        *cd.UPSTREAM_LINKS,
        tiles_link,
        *[{"rel": "item", "href": f"./{it['id']}/{it['id']}.json", "type": GEOJSON,
           "title": it["properties"]["title"]} for it in items],
    ]
    return {
        "type": "Collection",
        "stac_version": "1.1.0",
        "stac_extensions": cd.COMMON_EXTENSIONS,
        "id": sector,
        "title": sector_title(sector),
        "description": description,
        "license": lic,
        "keywords": ["Climate TRACE", "greenhouse gas", "emissions", name.lower(),
                     *sorted(s.replace("-", " ") for s in subs)],
        "providers": cd.PROVIDERS,
        "extent": {
            "spatial": {"bbox": [union_bbox([f["bbox"] for f in subs.values()])]},
            "temporal": {"interval": [[min(f["start"] for f in subs.values()), max(f["end"] for f in subs.values())]]},
        },
        "updated": facts["built"],
        "version": version,
        "climatetrace:release": version,
        "climatetrace:summary_year": year,
        "climatetrace:source_count": facts["sources"]["rows"],
        "climatetrace:gases": ct.GASES,
        "climatetrace:units": "metric tonnes; tonnes of CO2-equivalent for co2e_100yr and co2e_20yr",
        "sci:citation": cd.citation(version),
        "table:primary_geometry": "geometry",
        "table:row_count": sum(f["rows"] for f in subs.values()),
        "table:columns": schema.columns(schema.EMISSIONS_COLUMNS),
        "assets": assets,
        "links": links,
    }


def make_city_collection(state: dict, specs: list[dict]) -> dict:
    facts = state["cities"]
    version = state["version"]
    directory = CATALOG / "city-boundaries"
    pkg = facts["package"]
    tiles_link, tiles_asset = tiles_link_and_asset("city-boundaries", "City boundaries (vector tiles)", facts["tiles"])
    assets = {
        "data": {
            "href": "./city-boundaries.parquet", "type": PARQUET, "roles": ["data"],
            "title": "City boundaries (GeoParquet)",
            "description": "GeoParquet 2.0, zstd, one MultiPolygon per functional urban area.",
            "file:size": facts["size"], "file:checksum": facts["checksum"], "table:row_count": facts["rows"],
        },
        **tiles_asset,
        **thumbnail_asset(directory, cd.CITY["title"]),
        **style_assets(directory, specs),
        "source": {
            "href": f"{ct.BASE_URL}/{version}/reference/geometries.gpkg.zip", "type": "application/zip",
            "roles": ["source"], "title": f"Climate TRACE {version} geometries.gpkg.zip",
            "description": "The GeoPackage this collection's city_aggregation_boundaries layer was read from. Its "
                           "other layer, gadm_aggregation_boundaries, is GADM data and is not mirrored.",
            "file:size": pkg["size"],
            **({"file:checksum": multihash(pkg["sha256"])} if pkg.get("sha256") else {}),
        },
    }
    links = [
        *common_links("city-boundaries/collection.json", cd.CITY["title"]),
        {"rel": "license", "href": cd.CC_BY, "type": "text/html", "title": "Creative Commons Attribution 4.0"},
        {"rel": "license", "href": cd.GHSL_FUA, "type": "text/html",
         "title": "GHSL Functional Urban Areas (EC JRC), CC BY 4.0"},
        *cd.UPSTREAM_LINKS,
        tiles_link,
    ]
    return {
        "type": "Collection",
        "stac_version": "1.1.0",
        "stac_extensions": cd.COMMON_EXTENSIONS,
        "id": cd.CITY["id"],
        "title": cd.CITY["title"],
        "description": cd.CITY["description"],
        "license": "CC-BY-4.0",
        "keywords": cd.CITY["keywords"],
        "providers": [
            {"name": "European Commission, Joint Research Centre (GHSL)", "roles": ["producer", "licensor"],
             "url": cd.GHSL_FUA},
            {**cd.PROVIDERS[0], "roles": ["processor"]},
            cd.PROVIDERS[1],
        ],
        "extent": {"spatial": {"bbox": [facts["bbox"]]},
                   "temporal": {"interval": [["2019-01-01T00:00:00Z", "2019-12-31T23:59:59Z"]]}},
        "updated": facts["built"],
        "version": version,
        "climatetrace:release": version,
        "sci:citation": cd.citation(version),
        "table:primary_geometry": "geometry",
        "table:row_count": facts["rows"],
        "table:columns": schema.columns(schema.CITY_COLUMNS),
        "assets": assets,
        "links": links,
    }


def write_root(child_links: list[dict], updated: str, version: str) -> None:
    icon = CATALOG / "_assets" / "icon.png"
    links = [
        {"rel": "self", "href": f"{cd.PUBLIC_BASE}/catalog.json", "type": JSON_T},
        {"rel": "root", "href": "./catalog.json", "type": JSON_T, "title": cd.CATALOG["title"]},
        *child_links,
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown", "title": "Catalog README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown", "title": "Catalog agent guide"},
        *cd.LICENSE_LINKS,
        *cd.UPSTREAM_LINKS,
        *cd.nav_links("catalog.json"),
    ]
    if icon.exists():
        links.append({"rel": "icon", "href": "./_assets/icon.png", "type": "image/png",
                      "title": "Smokestack symbol (catalog icon)"})
    write_json(CATALOG / "catalog.json", {
        "type": "Catalog",
        "stac_version": "1.1.0",
        "stac_extensions": ["https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json",
                            "https://stac-extensions.github.io/version/v1.2.0/schema.json"],
        "id": cd.CATALOG["id"],
        "title": cd.CATALOG["title"],
        "description": cd.CATALOG["description"],
        "keywords": cd.CATALOG["keywords"],
        "updated": updated,
        "version": version,
        "links": links,
    })


def prune(directory: Path, subsectors: set[str], style_files: set[str]) -> None:
    """Remove generated files the state no longer describes: the item
    directory of a subsector upstream dropped (its JSON and its local data
    file) and a style whose gas has no positive totals any more. The bucket
    keeps its copies; tools/publish.py never deletes."""
    for item_json in directory.glob("*/*.json"):
        sub = item_json.parent
        if item_json.stem == sub.name and sub.name not in subsectors:
            shutil.rmtree(sub)
    for style in (directory / "styles").glob("*.json"):
        if style.name not in style_files:
            style.unlink()


def main() -> int:
    state = json.loads(STATE.read_text())
    missing = set(ct.SECTORS) - set(state["collections"])
    if missing:
        raise SystemExit(f"state/release.json lacks sectors {sorted(missing)}: run tools/build.py")
    child_links = []
    specs_by_sector = {}
    for sector in ct.SECTORS:
        facts = state["collections"][sector]
        directory = CATALOG / sector
        specs = styles.write_styles(CATALOG, sector, facts)
        items = []
        for sub in sorted(facts["subsectors"]):
            item = make_item(sector, sub, facts["subsectors"][sub], state, facts["built"])
            write_json(directory / sub / f"{sub}.json", item)
            items.append(item)
        prune(directory, set(facts["subsectors"]), {f"{spec['name']}.json" for spec in specs})
        mirror = directory / "items.parquet"
        write_items_parquet([absolute_hrefs(it, f"{sector}/{it['id']}/{it['id']}.json") for it in items], mirror)
        write_json(directory / "collection.json", make_collection(sector, facts, state, items, mirror, specs))
        specs_by_sector[sector] = specs
        child_links.append({"rel": "child", "href": f"./{sector}/collection.json", "type": JSON_T,
                            "title": sector_title(sector)})
    specs = styles.write_city_style(CATALOG)
    write_json(CATALOG / "city-boundaries" / "collection.json", make_city_collection(state, specs))
    docs.write_docs(CATALOG, state, specs_by_sector)
    child_links.append({"rel": "child", "href": "./city-boundaries/collection.json", "type": JSON_T,
                        "title": cd.CITY["title"]})
    updated = max([state["collections"][s]["built"] for s in ct.SECTORS] + [state["cities"]["built"]])
    write_root(child_links, updated, state["version"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
