#!/usr/bin/env python3
"""Offline tests of the conversion in tools/ct.py, on a synthetic package.

- stage_gas drops the excluded columns (iso3_country, sector), nulls the
  GADM-derived source_name, keeps other names, joins confidence, and never
  reads the ownership CSV (the fixture's ownership member is not valid CSV
  for this schema, so reading it would fail);
- stage_gas refuses a confidence or sources row of another gas and a
  changed header;
- subsectors_in lists only emissions-sources members;
- interleave writes blocks of every gas in turn, keeps a short final block,
  and refuses gases whose source and month grids differ or whose lengths
  differ.

Run: python3 tests/test_convert.py
"""
from __future__ import annotations

import csv
import io
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ct  # noqa: E402

import duckdb  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

V = "v5.10.0"
SUB = "test-mining"
errors: list[str] = []


def check(cond: bool, what: str) -> None:
    if not cond:
        errors.append(what)


def csv_text(columns: list[str], rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=columns, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in columns})
    return buf.getvalue()


def source_rows(gas: str, months: int = 3) -> list[dict]:
    rows = []
    for sid, name, ref, lon in ((1, "Big Mine", "", 10.0), (2, "Some District", "gadm_ABC.1_1", 20.0)):
        for m in range(1, months + 1):
            rows.append({"source_id": sid, "source_name": name, "source_type": "mine", "iso3_country": "ABC",
                         "sector": "mineral-extraction", "subsector": SUB,
                         "start_time": f"2025-{m:02d}-01 00:00:00", "end_time": f"2025-{m:02d}-28 00:00:00",
                         "lat": 5.0, "lon": lon, "geometry_ref": ref, "gas": gas,
                         "emissions_quantity": 100.0 * sid + m, "temporal_granularity": "month",
                         "created_date": "2026-01-01 00:00:00", "modified_date": "2026-01-01 00:00:00"})
    return rows


def conf_rows(gas: str, months: int = 3) -> list[dict]:
    return [{"source_id": sid, "source_name": "x", "iso3_country": "ABC", "sector": "mineral-extraction",
             "subsector": SUB, "start_time": f"2025-{m:02d}-01 00:00:00", "end_time": f"2025-{m:02d}-28 00:00:00",
             "source_type": "high", "gas": gas, "emissions_quantity": "medium",
             "created_date": "2026-01-01 00:00:00", "modified_date": "2026-01-01 00:00:00"}
            for sid in (1, 2) for m in range(1, months + 1)]


def package(path: Path, gas: str, conf_gas: str | None = None, src_gas: str | None = None,
            header: list[str] | None = None) -> Path:
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(ct.member(SUB, V, False),
                    csv_text(header or list(ct.SOURCE_COLUMNS), source_rows(src_gas or gas)))
        zf.writestr(ct.member(SUB, V, True), csv_text(list(ct.CONFIDENCE_COLUMNS), conf_rows(conf_gas or gas)))
        # GEM ownership data: never read. Not a CSV of the known shape.
        zf.writestr(f"DATA/{SUB}_emissions_sources_ownership{ct.version_suffix(V)}.csv", "\x00not,for,reading\n")
        zf.writestr(f"DATA/{SUB}_country_emissions{ct.version_suffix(V)}.csv", "iso3_country,x\nABC,1\n")
    return path


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    con = duckdb.connect()

    zp = package(tmp / "co2.zip", "co2")
    check(ct.subsectors_in(zp, V) == [SUB], f"subsectors_in: {ct.subsectors_in(zp, V)}")
    out, n = ct.stage_gas(con, zp, SUB, V, "co2", tmp)
    check(n == 6, f"staged rows {n}")
    table = pq.read_table(out)
    cols = table.column_names
    for dropped in ("iso3_country", "sector"):
        check(dropped not in cols, f"{dropped} survived staging")
    check({"lon", "lat"} <= set(cols), "lon and lat are kept for the geometry step")
    names = dict(zip(table.column("source_id").to_pylist(), table.column("source_name").to_pylist()))
    check(names[1] == "Big Mine", f"a facility name was lost: {names[1]}")
    check(names[2] is None, f"a GADM region name survived: {names[2]}")
    conf = set(table.column("confidence_emissions_quantity").to_pylist())
    check(conf == {"medium"}, f"confidence not joined: {conf}")

    for kwargs, what in (({"conf_gas": "ch4"}, "a confidence row of another gas"),
                         ({"src_gas": "ch4"}, "a sources row of another gas"),
                         ({"header": [c for c in ct.SOURCE_COLUMNS if c != "capacity"] + ["capacity"]},
                          "a changed header")):
        bad = package(tmp / "bad.zip", "co2", **kwargs)
        work = tmp / "bad"
        work.mkdir(exist_ok=True)
        try:
            ct.stage_gas(con, bad, SUB, V, "co2", work)
            errors.append(f"stage_gas accepted {what}")
        except RuntimeError:
            pass

    # interleave: three gases, five rows each, blocks of two.
    def part(name: str, gas: str, sids: list[int]) -> Path:
        t = pa.table({"source_id": pa.array(sids, pa.int64()),
                      "start_time": pa.array([0] * len(sids), pa.int64()),
                      "gas": [gas] * len(sids)})
        p = tmp / name
        pq.write_table(t, p, row_group_size=3)
        return p

    sids = [5, 6, 7, 8, 9]
    parts = [part(f"{g}.sorted", g, sids) for g in ("a", "b", "c")]
    dest = tmp / "mixed.parquet"
    ct.interleave(parts, dest, 2)
    got = pq.read_table(dest).to_pylist()
    want = [(g, s) for block in ([5, 6], [7, 8], [9]) for g in ("a", "b", "c") for s in block]
    check([(r["gas"], r["source_id"]) for r in got] == want, f"interleave order: {got}")

    for other, what in (([5, 6, 7, 9, 8], "a different grid"), ([5, 6, 7, 8], "a shorter gas")):
        bad = [parts[0], part("x.sorted", "x", other)]
        try:
            ct.interleave(bad, tmp / "bad.parquet", 2)
            errors.append(f"interleave accepted {what}")
        except RuntimeError:
            pass

if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)
print("OK: staging drops the excluded fields, skips ownership, and interleaving keeps every gas aligned")
