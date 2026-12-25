"""Climate TRACE source facts and the CSV-to-GeoParquet conversion.

Everything that knows the shape of the upstream download lives here:
the bucket layout, the sector packages, the CSV columns, the fields this
mirror drops for licence reasons, and the SQL that turns one subsector's
five gas CSVs into one GeoParquet file.

The upstream bucket is public and listable (s3://downloads.climatetrace.org,
us-east-2). Every sector package is a zip that holds, per subsector,
``DATA/<subsector>_emissions_sources_<v>.csv`` and
``DATA/<subsector>_emissions_sources_confidence_<v>.csv``. One package holds
one gas.
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import zipfile
from pathlib import Path

BUCKET = "downloads.climatetrace.org"
BASE_URL = f"https://{BUCKET}"
LIST_URL = f"https://s3.us-east-2.amazonaws.com/{BUCKET}"

# The greenhouse-gas packages. Climate TRACE also publishes air-pollutant
# packages (pm2_5, nox, ...) under the same prefix; this mirror carries the
# greenhouse gases only (see README, "What is not mirrored").
GASES = ["co2e_100yr", "co2e_20yr", "co2", "ch4", "n2o"]

GAS_TITLES = {
    "co2e_100yr": "CO2-equivalent, 100-year GWP (AR6)",
    "co2e_20yr": "CO2-equivalent, 20-year GWP (AR6)",
    "co2": "Carbon dioxide (CO2)",
    "ch4": "Methane (CH4)",
    "n2o": "Nitrous oxide (N2O)",
}

# Collection id -> package file stem. fluorinated_gases.zip holds country
# totals only (no emissions sources), so it is not a collection here.
SECTORS = {
    "power": "power",
    "manufacturing": "manufacturing",
    "fossil-fuel-operations": "fossil_fuel_operations",
    "mineral-extraction": "mineral_extraction",
    "transportation": "transportation",
    "buildings": "buildings",
    "waste": "waste",
    "agriculture": "agriculture",
    "forestry-and-land-use": "forestry_and_land_use",
}

# Columns of <subsector>_emissions_sources_<v>.csv, in file order, with the
# types they are read as. The other1..other10 fields change meaning by
# subsector (the *_def column names them), so they stay text.
SOURCE_COLUMNS = {
    "source_id": "BIGINT",
    "source_name": "VARCHAR",
    "source_type": "VARCHAR",
    "iso3_country": "VARCHAR",
    "sector": "VARCHAR",
    "subsector": "VARCHAR",
    "start_time": "TIMESTAMP",
    "end_time": "TIMESTAMP",
    "lat": "DOUBLE",
    "lon": "DOUBLE",
    "geometry_ref": "VARCHAR",
    "gas": "VARCHAR",
    "emissions_quantity": "DOUBLE",
    "temporal_granularity": "VARCHAR",
    "activity": "DOUBLE",
    "activity_units": "VARCHAR",
    "emissions_factor": "DOUBLE",
    "emissions_factor_units": "VARCHAR",
    "capacity": "DOUBLE",
    "capacity_units": "VARCHAR",
    "capacity_factor": "DOUBLE",
    **{f"other{i}{suffix}": "VARCHAR" for i in range(1, 11) for suffix in ("", "_def")},
    "created_date": "TIMESTAMP",
    "modified_date": "TIMESTAMP",
}
# The loop above yields other1, other1_def, other2, ... in file order.

CONFIDENCE_COLUMNS = {
    "source_id": "BIGINT",
    "source_name": "VARCHAR",
    "iso3_country": "VARCHAR",
    "sector": "VARCHAR",
    "subsector": "VARCHAR",
    "start_time": "TIMESTAMP",
    "end_time": "TIMESTAMP",
    "source_type": "VARCHAR",
    "capacity": "VARCHAR",
    "capacity_factor": "VARCHAR",
    "activity": "VARCHAR",
    "gas": "VARCHAR",
    "emissions_factor": "VARCHAR",
    "emissions_quantity": "VARCHAR",
    "created_date": "TIMESTAMP",
    "modified_date": "TIMESTAMP",
}

# The confidence columns this mirror keeps, renamed with a prefix so they
# sit beside the values they grade.
CONFIDENCE_KEPT = ["source_type", "capacity", "capacity_factor", "activity",
                   "emissions_factor", "emissions_quantity"]
CONFIDENCE_LEVELS = ["very high", "high", "medium", "low", "very low"]

# Licence exclusions, applied to every row. See README "Licence and what
# was removed".
#  - iso3_country: Climate TRACE takes country codes, names and boundaries
#    from GADM 4.1, whose licence forbids redistribution. Dropped; the
#    ne_adm0_a3 / ne_country columns are derived from Natural Earth instead.
#  - source_name of a GADM-aggregated source: the name is the GADM region
#    name. Set to NULL where geometry_ref starts with "gadm_".
#  - *_ownership_<v>.csv: Global Energy Monitor ownership data. Not read.
DROPPED_COLUMNS = ["iso3_country", "lat", "lon", "sector"]

# Natural Earth 1:10m admin-0 countries, public domain, pinned to a tag.
NATURAL_EARTH_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
                     "v5.1.2/geojson/ne_10m_admin_0_countries.geojson")
# A source outside every country polygon (ports, platforms, coastal plants
# on a generalised coastline) takes the nearest country within this many
# degrees. Further out (open sea) it stays NULL.
NEAREST_COUNTRY_DEG = 0.25

WORLD = "ST_Extent(ST_MakeEnvelope(-180, -90, 180, 90))"
BBOX = ("{'xmin': ST_XMin(geometry), 'ymin': ST_YMin(geometry), "
        "'xmax': ST_XMax(geometry), 'ymax': ST_YMax(geometry)} AS bbox")


def sql_literal(value) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def package_key(version: str, gas: str, sector: str) -> str:
    """Bucket key of one sector package; version is e.g. 'v5.10.0' or 'latest'."""
    return f"{version}/sector_packages/{gas}/{SECTORS[sector]}.zip"


def package_url(version: str, gas: str, sector: str) -> str:
    return f"{BASE_URL}/{package_key(version, gas, sector)}"


def version_suffix(version: str) -> str:
    """'v5.10.0' -> '_v5_10_0', the suffix on every CSV in the package."""
    if not re.fullmatch(r"v\d+\.\d+\.\d+", version):
        raise ValueError(f"not a release version: {version!r}")
    return "_" + version.replace(".", "_")


def subsectors_in(zip_path: Path, version: str) -> list[str]:
    """Subsectors with an emissions-sources CSV in one package, sorted."""
    suffix = version_suffix(version)
    pattern = re.compile(rf"DATA/(.+)_emissions_sources{re.escape(suffix)}\.csv$")
    with zipfile.ZipFile(zip_path) as zf:
        names = [m.group(1) for n in zf.namelist() if (m := pattern.match(n))]
    return sorted(names)


def member(subsector: str, version: str, confidence: bool) -> str:
    kind = "emissions_sources_confidence" if confidence else "emissions_sources"
    return f"DATA/{subsector}_{kind}{version_suffix(version)}.csv"


def csv_header(zip_path: Path, name: str) -> list[str]:
    with zipfile.ZipFile(zip_path) as zf, zf.open(name) as fh:
        line = fh.readline().decode("utf-8-sig").strip()
    return line.split(",")


ARROW_TYPES = {"BIGINT": "int64", "VARCHAR": "string", "DOUBLE": "float64", "TIMESTAMP": "timestamp[us]"}


def csv_to_parquet(zip_path: Path, name: str, columns: dict[str, str], dest: Path) -> int:
    """Stream one zip member through pyarrow's CSV reader into Parquet.

    unzip -p decompresses in a child process and pyarrow parses block by
    block, so a 27 GB CSV never lands on disk or in memory. Every column
    gets its declared type, and a value that does not parse fails the
    build. Returns the row count.
    """
    import pyarrow as pa
    import pyarrow.csv as pacsv
    import pyarrow.parquet as pq

    schema = pa.schema([(k, pa.type_for_alias(ARROW_TYPES[v])) for k, v in columns.items()])
    proc = subprocess.Popen(["unzip", "-p", str(zip_path), name], stdout=subprocess.PIPE)
    rows = 0
    try:
        reader = pacsv.open_csv(
            proc.stdout,
            read_options=pacsv.ReadOptions(block_size=64 << 20, use_threads=True),
            convert_options=pacsv.ConvertOptions(
                column_types=schema, null_values=["", "N/A"], strings_can_be_null=True,
                timestamp_parsers=["%Y-%m-%d %H:%M:%S", pacsv.ISO8601]),
        )
        if reader.schema.names != list(columns):
            raise RuntimeError(f"{zip_path.name}:{name}: columns {reader.schema.names}")
        with pq.ParquetWriter(dest, schema, compression="zstd") as writer:
            for batch in reader:
                writer.write_batch(batch)
                rows += batch.num_rows
    finally:
        proc.stdout.close()
        code = proc.wait()
    if code != 0:
        raise RuntimeError(f"unzip -p {zip_path} {name} exited {code}")
    return rows


def stage_gas(con, zip_path: Path, subsector: str, version: str, gas: str, workdir: Path) -> tuple[Path, int]:
    """One gas of one subsector: sources joined to confidence, as Parquet.

    Returns the staged file and its row count. Fails when the CSV header is
    not the one this module knows, when a row's gas is not the package's
    gas, or when the confidence join adds or loses rows.
    """
    for confidence, expected in ((False, SOURCE_COLUMNS), (True, CONFIDENCE_COLUMNS)):
        name = member(subsector, version, confidence)
        header = csv_header(zip_path, name)
        if header != list(expected):
            raise RuntimeError(f"{zip_path.name}:{name}: header changed upstream: {header}")
    conf_pq = workdir / f"{subsector}.{gas}.conf.parquet"
    conf_raw = workdir / f"{subsector}.{gas}.conf-raw.parquet"
    csv_to_parquet(zip_path, member(subsector, version, True), CONFIDENCE_COLUMNS, conf_raw)
    con.execute(f"""COPY (SELECT source_id, start_time, gas,
                           {', '.join(f'{c} AS confidence_{c}' for c in CONFIDENCE_KEPT)}
                         FROM read_parquet({sql_literal(conf_raw)}))
                    TO {sql_literal(conf_pq)} (FORMAT parquet, COMPRESSION zstd)""")
    conf_raw.unlink()
    bad = con.execute(f"SELECT count(*) FROM {sql_literal(conf_pq)} WHERE gas IS DISTINCT FROM ?", [gas]).fetchone()[0]
    if bad:
        raise RuntimeError(f"{subsector}: {bad} confidence rows in the {gas} package carry another gas")
    dup = con.execute(f"""SELECT count(*) FROM (SELECT source_id, start_time, gas FROM {sql_literal(conf_pq)}
                          GROUP BY ALL HAVING count(*) > 1)""").fetchone()[0]
    if dup:
        raise RuntimeError(f"{subsector} {gas}: {dup} duplicate confidence keys")
    src_pq = workdir / f"{subsector}.{gas}.src.parquet"
    csv_to_parquet(zip_path, member(subsector, version, False), SOURCE_COLUMNS, src_pq)
    bad = con.execute(f"SELECT count(*) FROM {sql_literal(src_pq)} WHERE gas IS DISTINCT FROM ?", [gas]).fetchone()[0]
    if bad:
        raise RuntimeError(f"{subsector}: {bad} rows in the {gas} package carry another gas")
    out = workdir / f"{subsector}.{gas}.parquet"
    keep = [c for c in SOURCE_COLUMNS if c not in DROPPED_COLUMNS and c != "source_name"]
    con.execute(f"""COPY (
        SELECT {', '.join('s.' + c for c in keep[:2])},
               CASE WHEN s.geometry_ref LIKE 'gadm\\_%' ESCAPE '\\' THEN NULL ELSE s.source_name END AS source_name,
               {', '.join('s.' + c for c in keep[2:])},
               {', '.join('c.confidence_' + c for c in CONFIDENCE_KEPT)},
               s.lon, s.lat
        FROM {sql_literal(src_pq)} s
        LEFT JOIN {sql_literal(conf_pq)} c
          ON s.source_id = c.source_id AND s.start_time = c.start_time AND s.gas = c.gas)
        TO {sql_literal(out)} (FORMAT parquet, COMPRESSION zstd)""")
    n_src = con.execute(f"SELECT count(*) FROM {sql_literal(src_pq)}").fetchone()[0]
    n_out = con.execute(f"SELECT count(*) FROM {sql_literal(out)}").fetchone()[0]
    if n_src != n_out:
        raise RuntimeError(f"{subsector} {gas}: confidence join changed the row count {n_src} -> {n_out}")
    src_pq.unlink()
    conf_pq.unlink()
    return out, n_out


def load_countries(con, cache: Path) -> None:
    """Natural Earth admin-0 polygons as table ne_countries."""
    import urllib.request

    dest = cache / "ne_10m_admin_0_countries.geojson"
    if not dest.exists():
        import os
        import tempfile

        cache.mkdir(parents=True, exist_ok=True)
        # A unique temporary name per worker: two workers that both find the
        # cache empty each download, and the atomic rename keeps one whole copy.
        fd, name = tempfile.mkstemp(prefix=dest.name + ".", suffix=".tmp", dir=cache)
        try:
            # fdopen first, so the descriptor is closed whatever fails next.
            with os.fdopen(fd, "wb") as out, urllib.request.urlopen(NATURAL_EARTH_URL, timeout=300) as resp:
                out.write(resp.read())
            os.replace(name, dest)
        except BaseException:
            Path(name).unlink(missing_ok=True)
            raise
    con.execute(f"""CREATE OR REPLACE TABLE ne_countries AS
                    SELECT ADM0_A3 AS ne_adm0_a3, NAME AS ne_country, geom AS geometry
                    FROM ST_Read({sql_literal(dest)})""")


def write_subsector(con, staged: list[Path], dest: Path) -> None:
    """Attach the Natural Earth country to the staged gases, order them
    along a Hilbert curve, and write GeoParquet 2.0 with a bbox covering
    column."""
    files = "[" + ", ".join(sql_literal(p) for p in staged) + "]"
    con.execute(f"CREATE OR REPLACE TEMP VIEW stg AS SELECT * FROM read_parquet({files})")
    # One country per distinct location: inside a polygon, else the nearest
    # within NEAREST_COUNTRY_DEG.
    con.execute(f"""CREATE OR REPLACE TEMP TABLE loc AS
        WITH pts AS (SELECT lon, lat, ST_Point(lon, lat) AS pt
                     FROM (SELECT DISTINCT lon, lat FROM stg WHERE lon IS NOT NULL AND lat IS NOT NULL)),
        inside AS (SELECT p.lon, p.lat, min(n.ne_adm0_a3) AS a3
                   FROM pts p JOIN ne_countries n ON ST_Intersects(n.geometry, p.pt) GROUP BY ALL),
        rest AS (SELECT p.* FROM pts p ANTI JOIN inside i USING (lon, lat)),
        near AS (SELECT r.lon, r.lat, arg_min(n.ne_adm0_a3, ST_Distance(n.geometry, r.pt)) AS a3
                 FROM rest r JOIN ne_countries n ON ST_DWithin(n.geometry, r.pt, {NEAREST_COUNTRY_DEG})
                 GROUP BY ALL)
        SELECT u.lon, u.lat, u.a3 AS ne_adm0_a3, n.ne_country
        FROM (SELECT * FROM inside UNION ALL SELECT * FROM near) u
        JOIN (SELECT DISTINCT ne_adm0_a3, ne_country FROM ne_countries) n ON n.ne_adm0_a3 = u.a3""")
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Sorting all gases at once spills the whole subsector (over 50 GB for
    # the cattle operations), which a CI runner's disk cannot hold. So each
    # gas is sorted on its own, by the same unique key, and the sorted gases
    # are interleaved in blocks of BLOCK_ROWS rows per gas: every gas holds
    # the same (source_id, start_time) grid, so row i of every gas is the
    # same source and month, and each block (one row group) covers one
    # stretch of the Hilbert curve with every gas in it.
    parts = []
    for path in staged:
        part = path.with_name(path.name + ".sorted")
        con.execute(f"""COPY (
            SELECT s.* EXCLUDE (lon, lat), l.ne_adm0_a3, l.ne_country,
                   ST_AsWKB(ST_Point(s.lon, s.lat)) AS geometry,
                   {{'xmin': s.lon, 'ymin': s.lat, 'xmax': s.lon, 'ymax': s.lat}} AS bbox
            FROM read_parquet({sql_literal(path)}) s LEFT JOIN loc l USING (lon, lat)
            ORDER BY ST_Hilbert(ST_Point(s.lon, s.lat), {WORLD}), s.source_id, s.start_time)
            TO {sql_literal(part)} (FORMAT parquet, COMPRESSION zstd)""")
        parts.append(part)
    # Intermediates stay in the worker's scratch directory, outside catalog/.
    mixed = staged[0].parent / f"{dest.stem}.mixed.parquet"
    interleave(parts, mixed, BLOCK_ROWS)
    for part in parts:
        part.unlink()
    # The finished file is written beside its destination (same disk, so the
    # rename is atomic) with a suffix git and tools/publish.py both skip, and
    # removed if anything fails.
    tmp = dest.with_name(dest.name + ".tmp")
    try:
        # A plain scan with insertion order kept streams without sorting.
        con.execute("SET preserve_insertion_order = true")
        try:
            con.execute(f"""COPY (SELECT * REPLACE (ST_GeomFromWKB(geometry) AS geometry)
                                  FROM read_parquet({sql_literal(mixed)}))
                TO {sql_literal(tmp)} (FORMAT parquet, COMPRESSION zstd,
                                       ROW_GROUP_SIZE {BLOCK_ROWS * len(parts)}, GEOPARQUET_VERSION 'V2')""")
        finally:
            con.execute("SET preserve_insertion_order = false")
        mixed.unlink()
        # gpio writes the covering metadata that names the bbox column.
        subprocess.run(["gpio", "add", "bbox-metadata", str(tmp)], check=True, capture_output=True)
        tmp.replace(dest)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    con.execute("DROP VIEW stg")
    con.execute("DROP TABLE loc")


# Rows per gas in one block of the interleaved file. A multiple of DuckDB's
# 2,048-row vector, so the row groups DuckDB writes line up with the blocks.
BLOCK_ROWS = 10240


def _blocks(path: Path, size: int):
    """Yield consecutive tables of exactly `size` rows (the last may be short)."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    pending, held = [], 0
    for batch in pq.ParquetFile(path).iter_batches(batch_size=size):
        pending.append(batch)
        held += batch.num_rows
        while held >= size:
            table = pa.Table.from_batches(pending)
            yield table.slice(0, size)
            rest = table.slice(size)
            pending, held = rest.to_batches(), rest.num_rows
    if held:
        yield pa.Table.from_batches(pending)


def interleave(parts: list[Path], dest: Path, size: int) -> None:
    """Write blocks of `size` rows from each sorted gas file in turn. Fails
    unless every block of every gas holds the same sources and months."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    schema = pq.ParquetFile(parts[0]).schema_arrow.remove_metadata()
    streams = [_blocks(p, size) for p in parts]
    writer = pq.ParquetWriter(dest, schema, compression="zstd")
    try:
        while True:
            blocks = [next(s, None) for s in streams]
            if all(b is None for b in blocks):
                break
            if any(b is None for b in blocks):
                raise RuntimeError(f"{dest.name}: the gases hold different numbers of rows")
            key = blocks[0].select(["source_id", "start_time"])
            for b in blocks[1:]:
                if not b.select(["source_id", "start_time"]).equals(key):
                    raise RuntimeError(f"{dest.name}: the gases do not share one source and month grid")
            for b in blocks:
                writer.write_table(pa.Table.from_batches(b.to_batches(), schema))
    finally:
        writer.close()


# tools/publish.py uploads in one part below this size, and in parts of this
# size from it on; the sync's server-side copies use the same settings.
S3_PART = 64 * 1024 * 1024


def s3_etag(path: Path) -> str:
    """The ETag S3 gives this file when uploaded as tools/publish.py does:
    the MD5 below S3_PART, else the MD5 of the 64 MiB part MD5s, "-<parts>"."""
    if path.stat().st_size < S3_PART:
        return md5_file(path)
    outer, parts = hashlib.md5(), 0  # noqa: S324 - matches the S3 ETag
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(S3_PART), b""):
            outer.update(hashlib.md5(chunk).digest())  # noqa: S324
            parts += 1
    return f"{outer.hexdigest()}-{parts}"


# Part sizes S3 clients commonly use for multipart uploads, in MiB.
_PART_MIB = (8, 16, 5, 10, 15, 32, 50, 64, 100, 128, 256, 512)


def etag_matches(path: Path, etag: str) -> bool:
    """True when the file's bytes give the S3 ETag: the MD5 of a single-part
    object, or the MD5 of the part MD5s of a multipart one ("<hex>-<parts>").
    The part size is not recorded, so the usual sizes are tried; one that
    reproduces a 128-bit digest identifies the bytes."""
    etag = etag.strip('"')
    size = path.stat().st_size
    if "-" not in etag:
        return md5_file(path) == etag
    digest, _, count = etag.partition("-")
    parts = int(count)
    for mib in _PART_MIB:
        part = mib * 1024 * 1024
        if not (part * (parts - 1) < size <= part * parts):
            continue
        outer = hashlib.md5()  # noqa: S324 - matches the S3 ETag
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(part), b""):
                outer.update(hashlib.md5(chunk).digest())  # noqa: S324
        if outer.hexdigest() == digest:
            return True
    return False


def row_hash(con, path: Path) -> str:
    """Order-independent content hash: sum of per-row hashes, plus the count."""
    value, count = con.execute(
        f"""SELECT sum(hash(t)::HUGEINT)::VARCHAR, count(*) FROM (
              SELECT * EXCLUDE (bbox) REPLACE (ST_AsWKB(geometry) AS geometry)
              FROM read_parquet({sql_literal(path)})) t""").fetchone()
    return f"{value}:{count}"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()
