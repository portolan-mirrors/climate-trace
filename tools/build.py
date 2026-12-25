#!/usr/bin/env python3
"""Build the data files of the Climate TRACE mirror from the sector packages.

    python3 tools/build.py --version v5.10.0 [--sectors power,waste] [--raw DIR] [--jobs N]

For each sector (one collection) and each subsector in its packages, the
five greenhouse-gas CSVs are joined to their confidence CSVs, stacked into
one long table (one row per source, month and gas) and written as
catalog/<sector>/<subsector>/<subsector>.parquet. Then, per sector:

  catalog/<sector>/<sector>-sources.parquet   one row per source, with its
                                              totals for the summary year
  catalog/<sector>/<sector>.pmtiles           tiles of that file

The facts (row counts, extents, sizes, checksums, row hashes, the upstream
ETags and the style breaks) go to state/release.json. tools/stac.py writes
the STAC from that file and reads no data, so CI can rebuild the STAC.

--raw DIR reads the packages from DIR/sector_packages/<gas>/<stem>.zip (an
earlier download). Otherwise the packages are downloaded into .cache/ one
sector at a time and deleted after use, which keeps a GitHub runner's disk
in budget.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ct  # noqa: E402

ROOT = HERE.parent
CATALOG = ROOT / "catalog"
STATE = ROOT / "state" / "release.json"
# Downloads, spill files and scratch. CT_CACHE moves it to a larger disk.
CACHE = Path(os.environ.get("CT_CACHE", ROOT / ".cache"))


def log(msg: str) -> None:
    print(f"[{dt.datetime.now(dt.timezone.utc):%H:%M:%S}] {msg}", flush=True)


USER_AGENT = "portolan-mirrors-climate-trace-build (+https://github.com/portolan-mirrors/climate-trace)"


def head(url: str) -> dict:
    """ETag, size and Last-Modified of one upstream object."""
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return {
            "etag": resp.headers["ETag"].strip('"'),
            "size": int(resp.headers["Content-Length"]),
            "last_modified": resp.headers["Last-Modified"],
        }


def verified(path: Path, expect: dict) -> bool:
    """True when the file is the upstream object HEAD described: same size,
    and bytes that reproduce its ETag."""
    return (path.exists() and path.stat().st_size == expect["size"]
            and ct.etag_matches(path, expect["etag"]))


def check_raw(path: Path, expect: dict) -> None:
    """A file from --raw must be the current upstream object."""
    if not verified(path, expect):
        raise RuntimeError(f"{path}: not the upstream object (size or ETag {expect['etag']} differs); "
                           "download it again or drop --raw")


def fetch(url: str, dest: Path, expect: dict) -> None:
    """Download url to dest, unless the cached copy already reproduces the
    upstream ETag (a size match alone is not enough: a package republished
    in place can keep its size)."""
    if verified(dest, expect):
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    subprocess.run(["curl", "-fsSL", "-A", USER_AGENT, "--retry", "5", "--retry-delay", "10", "-o", str(tmp), url],
                   check=True)
    if not verified(tmp, expect):
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"{url}: the download does not match the HEAD (size {expect['size']}, "
                           f"ETag {expect['etag']}); the object may have changed mid-run")
    tmp.replace(dest)


def connect(workdir: Path, memory: str, threads: int):
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial")
    con.execute(f"SET memory_limit='{memory}'; SET threads={threads}; SET preserve_insertion_order=false")
    tmp = workdir / "spill"
    tmp.mkdir(parents=True, exist_ok=True)
    con.execute(f"SET temp_directory={ct.sql_literal(tmp)}")
    return con


def build_subsector(sector: str, subsector: str, zips: dict[str, Path], version: str,
                    memory: str, threads: int) -> dict:
    """Worker: one subsector, all gases. Returns its facts."""
    workdir = Path(tempfile.mkdtemp(prefix=f"{subsector}.", dir=CACHE / "work"))
    try:
        con = connect(workdir, memory, threads)
        ct.load_countries(con, CACHE)
        t0 = time.time()
        staged, gas_rows = [], {}
        for gas in ct.GASES:
            path, n = ct.stage_gas(con, zips[gas], subsector, version, gas, workdir)
            staged.append(path)
            gas_rows[gas] = n
        dest = CATALOG / sector / subsector / f"{subsector}.parquet"
        ct.write_subsector(con, staged, dest)
        for p in staged:
            p.unlink()
        facts = subsector_facts(con, dest)
        facts["gas_rows"] = gas_rows
        facts["hash"] = ct.row_hash(con, dest)
        facts.update(size=dest.stat().st_size, checksum=ct.sha256_file(dest), md5=ct.md5_file(dest),
                     etag=ct.s3_etag(dest))
        con.close()
        log(f"  {sector}/{subsector}: {facts['rows']:,} rows, {facts['sources']:,} sources, "
            f"{facts['size'] / 1e6:,.1f} MB in {time.time() - t0:,.0f} s")
        return facts
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def outward(values: tuple[float, float, float, float]) -> list[float]:
    import math

    xmin, ymin, xmax, ymax = values
    return [math.floor(xmin * 1e4) / 1e4, math.floor(ymin * 1e4) / 1e4,
            math.ceil(xmax * 1e4) / 1e4, math.ceil(ymax * 1e4) / 1e4]


def subsector_facts(con, path: Path) -> dict:
    p = ct.sql_literal(path)
    row = con.execute(f"""SELECT count(*), count(DISTINCT source_id),
                                 min(bbox.xmin), min(bbox.ymin), max(bbox.xmax), max(bbox.ymax),
                                 strftime(min(start_time), '%Y-%m-%dT%H:%M:%SZ'),
                                 strftime(max(end_time), '%Y-%m-%dT%H:%M:%SZ'),
                                 count(*) FILTER (WHERE geometry IS NULL),
                                 count(DISTINCT source_id) FILTER (WHERE source_name IS NULL),
                                 count(DISTINCT source_id) FILTER (WHERE ne_adm0_a3 IS NULL)
                          FROM read_parquet({p})""").fetchone()
    granularity = [r[0] for r in con.execute(
        f"SELECT DISTINCT temporal_granularity FROM read_parquet({p}) ORDER BY 1 NULLS LAST").fetchall()]
    # The other1..other10 fields change meaning by subsector; their *_def
    # columns name them. Record the names so the docs can list them.
    others = {}
    for i in range(1, 11):
        defs = [r[0] for r in con.execute(
            f"SELECT DISTINCT other{i}_def FROM read_parquet({p}) WHERE other{i}_def IS NOT NULL "
            f"AND other{i}_def <> '' ORDER BY 1").fetchall()]
        if defs:
            others[f"other{i}"] = defs
    # How the sources are located: GADM areas, GHSL urban areas, or a point
    # of their own (facilities, ports, airports).
    kinds = dict(con.execute(
        f"""SELECT CASE WHEN geometry_ref LIKE 'gadm\\_%' ESCAPE '\\' THEN 'gadm'
                        WHEN geometry_ref LIKE 'ghs-fua\\_%' ESCAPE '\\' THEN 'ghs-fua'
                        WHEN geometry_ref IS NULL THEN 'none' ELSE 'other' END, count(DISTINCT source_id)
            FROM read_parquet({p}) GROUP BY 1 ORDER BY 1""").fetchall())
    return {
        "rows": row[0],
        "sources": row[1],
        "geometry_ref_kinds": kinds,
        "bbox": outward(row[2:6]) if row[2] is not None else None,
        "start": row[6],
        "end": row[7],
        "rows_without_geometry": row[8],
        "sources_without_name": row[9],
        "sources_without_country": row[10],
        "temporal_granularity": granularity,
        "other_fields": others,
    }


# The descriptive columns of the sources file, in order, from each source's
# latest time step.
LATEST_FIELDS = ["subsector", "source_name", "source_type", "geometry_ref", "capacity", "capacity_units",
                 "ne_adm0_a3", "ne_country"]


def summary_year(con, files: list[Path]) -> int:
    """The latest calendar year in which the co2e_100yr rows cover all twelve
    months, across every subsector file given."""
    lst = "[" + ", ".join(ct.sql_literal(f) for f in files) + "]"
    row = con.execute(f"""SELECT max(y) FROM (
        SELECT year(start_time) AS y FROM read_parquet({lst})
        WHERE gas = 'co2e_100yr' AND temporal_granularity = 'month'
        GROUP BY 1 HAVING count(DISTINCT month(start_time)) = 12)""").fetchone()
    if row[0] is None:
        raise RuntimeError("no calendar year with twelve months of co2e_100yr data")
    return int(row[0])


def build_sources(con, sector: str, files: list[Path], year: int, workdir: Path) -> dict:
    """One row per source with its totals for `year`, as GeoParquet.

    Aggregated one subsector file at a time (a source belongs to one
    subsector; the row check below fails otherwise), because mode() and
    count(DISTINCT) cannot spill and the agriculture sector at once does
    not fit a runner's memory."""
    lst = "[" + ", ".join(ct.sql_literal(f) for f in files) + "]"
    gas_cols = ",\n".join(
        f"sum(emissions_quantity) FILTER (WHERE gas = '{g}' AND year(start_time) = {year}) AS {g}"
        for g in ct.GASES)
    parts = []
    for i, f in enumerate(files):
        part = workdir / f"sources.{i}.parquet"
        con.execute(f"""COPY (
            WITH t AS (
              -- The descriptive fields all come from one row, the source's latest
              -- co2e_100yr time step, NULLs included (arg_max_null), so a NULL
              -- in the latest month is not back-filled from an older one.
              SELECT source_id,
                     arg_max_null({{'subsector': subsector, 'source_name': source_name, 'source_type': source_type,
                                   'geometry_ref': geometry_ref, 'capacity': capacity,
                                   'capacity_units': capacity_units, 'ne_adm0_a3': ne_adm0_a3,
                                   'ne_country': ne_country, 'geometry': ST_AsWKB(geometry)}}, start_time)
                       FILTER (WHERE gas = 'co2e_100yr') AS latest,
                     {year} AS summary_year,
                     {gas_cols},
                     mode(confidence_emissions_quantity ORDER BY confidence_emissions_quantity)
                       FILTER (WHERE gas = 'co2e_100yr' AND year(start_time) = {year}) AS confidence_co2e_100yr,
                     count(DISTINCT month(start_time))
                       FILTER (WHERE gas = 'co2e_100yr' AND year(start_time) = {year}) AS months_reported
              FROM read_parquet({ct.sql_literal(f)})
              GROUP BY source_id)
            SELECT source_id,
                   {', '.join(f'latest.{c} AS {c}' for c in LATEST_FIELDS)},
                   * EXCLUDE (source_id, latest),
                   latest.geometry AS geometry
            FROM t)
            TO {ct.sql_literal(part)} (FORMAT parquet, COMPRESSION zstd)""")
        parts.append(part)
    plist = "[" + ", ".join(ct.sql_literal(p) for p in parts) + "]"
    dest = CATALOG / sector / f"{sector}-sources.parquet"
    tmp = dest.with_name(dest.name + ".tmp")
    con.execute(f"""COPY (
        SELECT * REPLACE (ST_GeomFromWKB(geometry) AS geometry),
               {{'xmin': ST_XMin(ST_GeomFromWKB(geometry)), 'ymin': ST_YMin(ST_GeomFromWKB(geometry)),
                 'xmax': ST_XMax(ST_GeomFromWKB(geometry)), 'ymax': ST_YMax(ST_GeomFromWKB(geometry))}} AS bbox
        FROM read_parquet({plist})
        ORDER BY ST_Hilbert(ST_GeomFromWKB(geometry), {ct.WORLD}), source_id)
        TO {ct.sql_literal(tmp)} (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 50000, GEOPARQUET_VERSION 'V2')""")
    for part in parts:
        part.unlink()
    # Checked before it replaces the current file, so a rejected build
    # leaves the file the state describes in place.
    t = ct.sql_literal(tmp)
    n, locations = con.execute(f"SELECT count(*), count(DISTINCT ST_AsWKB(geometry)) FROM read_parquet({t})").fetchone()
    expected = con.execute(f"SELECT count(DISTINCT source_id) FROM read_parquet({lst})").fetchone()[0]
    if n != expected:
        tmp.unlink()
        raise RuntimeError(f"{sector}: sources file has {n} rows, the subsectors {expected} sources "
                           "(a source in two subsectors?)")
    subprocess.run(["gpio", "add", "bbox-metadata", str(tmp)], check=True, capture_output=True)
    tmp.replace(dest)
    p = ct.sql_literal(dest)
    return {
        "rows": n,
        "locations": locations,
        "hash": ct.row_hash(con, dest),
        "size": dest.stat().st_size,
        "checksum": ct.sha256_file(dest),
        "md5": ct.md5_file(dest),
        "etag": ct.s3_etag(dest),
        "breaks": style_breaks(con, dest),
        "subsector_counts": dict(con.execute(
            f"SELECT subsector, count(*) FROM read_parquet({p}) GROUP BY 1 ORDER BY 1").fetchall()),
        "confidence_counts": {str(k): v for k, v in con.execute(
            f"SELECT confidence_co2e_100yr, count(*) FROM read_parquet({p}) GROUP BY 1 ORDER BY 1").fetchall()},
    }


def nice(x: float) -> float:
    """Round a positive break down to 1, 2 or 5 times a power of ten."""
    import math

    if x <= 0:
        return 0
    e = math.floor(math.log10(x))
    m = x / 10 ** e
    m = 5 if m >= 5 else 2 if m >= 2 else 1
    return float(m * 10 ** e)


def style_breaks(con, path: Path) -> dict:
    """Per gas, five ascending class breaks at the 50/75/90/97/99.5th
    percentiles of positive annual totals, rounded to nice numbers."""
    out = {}
    for g in ct.GASES:
        qs = con.execute(
            f"""SELECT quantile_cont({g}, [0.5, 0.75, 0.9, 0.97, 0.995]), count(*)
                FROM read_parquet({ct.sql_literal(path)}) WHERE {g} > 0""").fetchone()
        if not qs[1]:
            out[g] = []
            continue
        breaks = []
        for v in qs[0]:
            b = nice(v)
            if b > 0 and (not breaks or b > breaks[-1]):
                breaks.append(b)
        out[g] = breaks
    return out


TILE_FIELDS = ["source_id", "source_name", "subsector", "source_type", "ne_adm0_a3", "summary_year",
               *ct.GASES, "confidence_co2e_100yr"]


def build_tiles(con, sector: str) -> dict:
    """Points of the sources file as PMTiles, biggest emitters drawn last and
    kept longest."""
    src = CATALOG / sector / f"{sector}-sources.parquet"
    work = CACHE / "work"
    work.mkdir(parents=True, exist_ok=True)
    seq = work / f"{sector}.geojsonl"
    con.execute(f"""COPY (SELECT {', '.join(TILE_FIELDS)}, geometry FROM read_parquet({ct.sql_literal(src)})
                          WHERE geometry IS NOT NULL ORDER BY coalesce(co2e_100yr, 0))
                    TO {ct.sql_literal(seq)} WITH (FORMAT gdal, DRIVER 'GeoJSONSeq')""")
    out = CATALOG / sector / f"{sector}.pmtiles"
    subprocess.run(
        ["tippecanoe", "-q", "-f", "-o", str(out), "-l", "sources", "-n", f"Climate TRACE {sector} sources",
         "-Z0", "-z10", "-r1", "--drop-densest-as-needed", "--extend-zooms-if-still-dropping",
         "--order-descending-by=co2e_100yr", "--no-tile-stats", str(seq)],
        check=True)
    seq.unlink()
    return {"size": out.stat().st_size, "checksum": ct.sha256_file(out), "md5": ct.md5_file(out),
            "etag": ct.s3_etag(out), "layer": "sources"}


def package_zips(sector: str, version: str, raw: Path | None, heads: dict) -> dict[str, Path]:
    zips = {}
    for gas in ct.GASES:
        if raw is not None:
            path = raw / "sector_packages" / gas / f"{ct.SECTORS[sector]}.zip"
            check_raw(path, heads[gas])
        else:
            path = CACHE / "packages" / version / gas / f"{ct.SECTORS[sector]}.zip"
            fetch(ct.package_url(version, gas, sector), path, heads[gas])
        zips[gas] = path
    return zips


def prepare_sector(sector: str, version: str, raw: Path | None) -> tuple[dict, dict[str, Path], list[str]]:
    """Upstream HEADs, local package paths and the subsector list of a sector."""
    heads = {g: head(ct.package_url(version, g, sector)) for g in ct.GASES}
    zips = package_zips(sector, version, raw, heads)
    for gas, path in zips.items():
        heads[gas]["sha256"] = ct.sha256_file(path)
    subs = ct.subsectors_in(zips["co2e_100yr"], version)
    for gas in ct.GASES[1:]:
        if ct.subsectors_in(zips[gas], version) != subs:
            raise RuntimeError(f"{sector}: the {gas} package lists other subsectors than co2e_100yr")
    log(f"{sector}: {len(subs)} subsectors: {', '.join(subs)}")
    return heads, zips, subs


def finish_sector(sector: str, heads: dict, zips: dict[str, Path], subs: list[str], facts: dict,
                  raw: Path | None, memory: str, threads: int) -> dict:
    """The sector's sources file and tiles, once its subsectors are built."""
    (CACHE / "work").mkdir(parents=True, exist_ok=True)
    workdir = Path(tempfile.mkdtemp(prefix=f"{sector}.", dir=CACHE / "work"))
    try:
        con = connect(workdir, memory, threads)
        files = [CATALOG / sector / s / f"{s}.parquet" for s in subs]
        year = summary_year(con, files)
        sources = build_sources(con, sector, files, year, workdir)
        tiles = build_tiles(con, sector)
        con.close()
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    if raw is None:
        for p in zips.values():
            p.unlink(missing_ok=True)
    log(f"{sector}: done, summary year {year}, {sources['rows']:,} sources, tiles {tiles['size'] / 1e6:,.1f} MB")
    return {"packages": heads, "subsectors": facts, "summary_year": year, "sources": sources, "tiles": tiles,
            "built": now()}


GEOMETRIES_MEMBER = "geometries/geometries.gpkg"


def build_cities(version: str, raw: Path | None, memory: str, threads: int) -> dict:
    """The city_aggregation_boundaries layer of geometries.gpkg as GeoParquet.

    Only this layer (GHSL functional urban areas, CC BY 4.0). The
    gadm_aggregation_boundaries layer is GADM and is not read.
    """
    url = f"{ct.BASE_URL}/{version}/reference/geometries.gpkg.zip"
    up = head(url)
    if raw is not None:
        zpath = raw / "reference" / "geometries.gpkg.zip"
        check_raw(zpath, up)
    else:
        zpath = CACHE / "packages" / version / "geometries.gpkg.zip"
        fetch(url, zpath, up)
    up["sha256"] = ct.sha256_file(zpath)
    (CACHE / "work").mkdir(parents=True, exist_ok=True)
    workdir = Path(tempfile.mkdtemp(prefix="cities.", dir=CACHE / "work"))
    try:
        con = connect(workdir, memory, threads)
        src = f"/vsizip/{zpath}/{GEOMETRIES_MEMBER}"
        cols = [r[0] for r in con.execute(
            f"DESCRIBE SELECT * FROM ST_Read({ct.sql_literal(src)}, layer='city_aggregation_boundaries')").fetchall()]
        if [c for c in cols if c != "fid"] != ["geometry_ref", "name", "alternate_names", "iso3_country", "geometry"]:
            raise RuntimeError(f"city_aggregation_boundaries columns changed upstream: {cols}")
        dest = CATALOG / "city-boundaries" / "city-boundaries.parquet"
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.name + ".tmp")
        con.execute(f"""COPY (
            SELECT geometry_ref, name, alternate_names, geometry, {ct.BBOX}
            FROM ST_Read({ct.sql_literal(src)}, layer='city_aggregation_boundaries')
            ORDER BY ST_Hilbert(ST_Centroid(geometry), {ct.WORLD}), geometry_ref)
            TO {ct.sql_literal(tmp)} (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 2000,
                                      GEOPARQUET_VERSION 'V2')""")
        subprocess.run(["gpio", "add", "bbox-metadata", str(tmp)], check=True, capture_output=True)
        tmp.replace(dest)
        p = ct.sql_literal(dest)
        n, xmin, ymin, xmax, ymax = con.execute(
            f"SELECT count(*), min(bbox.xmin), min(bbox.ymin), max(bbox.xmax), max(bbox.ymax) FROM read_parquet({p})"
        ).fetchone()
        facts = {"rows": n, "bbox": outward((xmin, ymin, xmax, ymax)), "hash": ct.row_hash(con, dest),
                 "size": dest.stat().st_size, "checksum": ct.sha256_file(dest), "md5": ct.md5_file(dest),
                 "etag": ct.s3_etag(dest),
                 "package": up}
        seq = workdir / "cities.geojsonl"
        con.execute(f"""COPY (SELECT geometry_ref, name, geometry FROM read_parquet({p}))
                        TO {ct.sql_literal(seq)} WITH (FORMAT gdal, DRIVER 'GeoJSONSeq')""")
        out = CATALOG / "city-boundaries" / "city-boundaries.pmtiles"
        subprocess.run(["tippecanoe", "-q", "-f", "-o", str(out), "-l", "cities", "-n", "Climate TRACE city boundaries",
                        "-Z0", "-z10", "--coalesce-densest-as-needed", "--extend-zooms-if-still-dropping",
                        "--no-tile-stats", str(seq)], check=True)
        facts["tiles"] = {"size": out.stat().st_size, "checksum": ct.sha256_file(out), "md5": ct.md5_file(out),
                          "etag": ct.s3_etag(out),
                          "layer": "cities"}
        con.close()
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    if raw is None:
        zpath.unlink(missing_ok=True)
    facts["built"] = now()
    log(f"city-boundaries: {facts['rows']:,} areas")
    return facts


# The data guide and schema file Climate TRACE ships in every package,
# also published on their own under <version>/about_the_data/.
DOCUMENTS = {
    "about-the-data": "about_the_data/about_the_data.pdf",
    "data-schema": "about_the_data/detailed_data_schema.csv",
}


def fetch_documents(version: str) -> dict:
    out = {}
    for key, rel in DOCUMENTS.items():
        url = f"{ct.BASE_URL}/{version}/{rel}"
        up = head(url)
        dest = CACHE / "docs" / version / rel.rsplit("/", 1)[1]
        fetch(url, dest, up)
        out[key] = {"url": url, "size": up["size"], "sha256": ct.sha256_file(dest), "etag": up["etag"]}
        if key == "data-schema":
            out[key]["fields"] = field_definitions(dest)
    return out


# The per-subsector columns of detailed_data_schema.csv that say what a
# subsector's fields mean. The docs quote them.
FIELD_KEYS = ["source_name", "source_type", "activity", "activity_units", "emissions_factor", "capacity",
              "capacity_units", "capacity_factor", "capacity_factor_units"]


def field_definitions(path: Path) -> dict:
    """Subsector -> what its fields mean, from Climate TRACE's data schema,
    for the asset definitions published as website downloads (the ones
    the sector packages hold). other<n> is the field's name in the schema
    and other<n>_def its unit or code list."""
    import csv

    out = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("Data available through", "").strip() != "Website downloads":
                continue
            sub = row["subsector"].strip()
            entry = out.setdefault(sub, {"assets": [], "fields": {}, "other": []})
            entry["assets"] += row["2026_asset-definition"].split()
            if entry["fields"]:
                continue  # a second asset definition of the subsector: same fields
            entry["fields"] = {k: " ".join(row[k].split()) for k in FIELD_KEYS if row.get(k, "").strip()}
            for n in range(1, 11):
                name = " ".join(row.get(f"other{n}", "").split())
                if name:
                    entry["other"].append([f"other{n}", name, " ".join(row.get(f"other{n}_def", "").split())])
    return out


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"collections": {}}


def save_state(state: dict, path: Path = STATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    tmp.replace(path)


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def stamp(state: dict) -> None:
    state["built"] = now()


def refacts(state: dict, sectors: list[str], args) -> None:
    """Recompute what derives from subsector files already built: their
    facts (keeping hash, size and checksum: the bytes did not change), and
    the sector's sources file and tiles. No package is read."""
    cities = state.get("cities") if not args.no_cities else None
    if cities:
        # The city files are not rebuilt; only their upload identities are
        # recorded, after checking they are the files the state names. First,
        # so a missing city file fails before any sector output is replaced.
        for facts, path in ((cities, CATALOG / "city-boundaries" / "city-boundaries.parquet"),
                            (cities["tiles"], CATALOG / "city-boundaries" / "city-boundaries.pmtiles")):
            if not path.exists() or ct.sha256_file(path) != facts["checksum"]:
                raise RuntimeError(f"{path}: not the file the state records (pass --no-cities to skip it)")
            facts["etag"] = ct.s3_etag(path)
    # Every input of every requested sector is checked before any output is
    # replaced, so a missing or changed file fails with nothing rewritten.
    for sector in sectors:
        for sub, old in state["collections"][sector]["subsectors"].items():
            dest = CATALOG / sector / sub / f"{sub}.parquet"
            if not dest.exists() or ct.sha256_file(dest) != old["checksum"]:
                raise RuntimeError(f"{dest}: not the file the state records")
    (CACHE / "work").mkdir(parents=True, exist_ok=True)
    workdir = Path(tempfile.mkdtemp(prefix="refacts.", dir=CACHE / "work"))
    try:
        con = connect(workdir, args.memory, args.threads)
        for sector in sectors:
            facts = state["collections"][sector]
            for sub, old in facts["subsectors"].items():
                dest = CATALOG / sector / sub / f"{sub}.parquet"
                old.update(subsector_facts(con, dest), etag=ct.s3_etag(dest))
                log(f"  refacts {sector}/{sub}")
            files = [CATALOG / sector / s / f"{s}.parquet" for s in sorted(facts["subsectors"])]
            year = summary_year(con, files)
            sources = build_sources(con, sector, files, year, workdir)
            changed = sources["hash"] != facts["sources"]["hash"] or year != facts["summary_year"]
            # The rewritten sources file and the rebuilt tiles replace their old facts either way;
            # the collection's built time moves only when the sources rows changed.
            facts.update(summary_year=year, sources=sources, tiles=build_tiles(con, sector))
            if changed:
                facts["built"] = now()
            log(f"{sector}: sources file and tiles rebuilt" + (" (rows changed)" if changed else ""))
        con.close()
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def finish(item, state: dict, args, out: Path) -> None:
    sector, heads, zips, subs, futures = item
    facts = {s: f.result() for s, f in futures.items()}
    state["collections"][sector] = finish_sector(sector, heads, zips, subs, facts, args.raw,
                                                 args.memory, args.threads)
    stamp(state)
    save_state(state, out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", required=True, help="release prefix in the upstream bucket, e.g. v5.10.0")
    ap.add_argument("--sectors", help="comma-separated collection ids, or 'none' (default: all)")
    ap.add_argument("--raw", type=Path, help="directory holding an earlier download of the release")
    ap.add_argument("--state-out", type=Path,
                    help="write this run's facts to a fragment file instead of state/release.json "
                         "(the sync builds sectors on separate runners and merges the fragments)")
    ap.add_argument("--refacts", action="store_true",
                    help="recompute the facts, sources files and tiles from the subsector files already built, "
                         "without reading any package")
    ap.add_argument("--no-cities", action="store_true", help="skip the city-boundaries collection")
    ap.add_argument("--jobs", type=int, default=2, help="subsectors built at once")
    ap.add_argument("--memory", default="5GB", help="DuckDB memory limit per worker")
    ap.add_argument("--threads", type=int, default=4, help="DuckDB threads per worker")
    args = ap.parse_args(argv)
    ct.version_suffix(args.version)
    if args.sectors == "none":
        sectors = []
    else:
        sectors = args.sectors.split(",") if args.sectors else list(ct.SECTORS)
    unknown = set(sectors) - set(ct.SECTORS)
    if unknown:
        ap.error(f"unknown sectors: {sorted(unknown)}")
    final = None
    if args.state_out and args.refacts:
        ap.error("--refacts rewrites the facts recorded in state/release.json; it cannot write a fragment")
    if args.state_out:
        state = {"collections": {}}
        out = args.state_out
    else:
        state = load_state()
        out = STATE
        if state.get("version") not in (None, args.version):
            missing = set(ct.SECTORS) - set(sectors)
            if missing or args.no_cities or args.refacts:
                ap.error(f"state records {state['version']}; a new release must rebuild every sector and the "
                         f"cities (missing: {sorted(missing)})")
            # A release transition starts from an empty state, written to a
            # separate file until every sector, the documents and the cities
            # are built, so a failure part way never leaves the canonical
            # state mixing two releases.
            state = {"collections": {}}
            out = STATE.with_name("release.partial.json")
            final = STATE
    state["version"] = args.version
    if args.refacts:
        refacts(state, sectors, args)
        save_state(state, out)
        return 0
    (CACHE / "work").mkdir(parents=True, exist_ok=True)
    # Without --raw each sector downloads its packages only when it starts,
    # so at most one sector's zips (about 7.5 GB for agriculture) are on disk.
    # With --raw every subsector of every sector is queued at once.
    with cf.ProcessPoolExecutor(max_workers=args.jobs) as pool:
        queued = []
        for sector in sectors:
            heads, zips, subs = prepare_sector(sector, args.version, args.raw)
            futures = {s: pool.submit(build_subsector, sector, s, zips, args.version, args.memory, args.threads)
                       for s in subs}
            queued.append((sector, heads, zips, subs, futures))
            if args.raw is None:
                finish(queued.pop(), state, args, out)
        for item in queued:
            finish(item, state, args, out)
    state["documents"] = fetch_documents(args.version)
    stamp(state)
    save_state(state, out)
    if not args.no_cities:
        state["cities"] = build_cities(args.version, args.raw, args.memory, args.threads)
        stamp(state)
        save_state(state, out)
    if final is not None:
        out.replace(final)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
