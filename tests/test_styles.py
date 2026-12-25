#!/usr/bin/env python3
"""Every style says something true about the data it draws.

For each sector collection:
- exactly one style asset carries the default role, and every style file on
  disk is registered;
- each style reads the collection's PMTiles through its rel:pmtiles link
  and a layer that link names;
- the same PMTiles is a visual asset with its size and checksum, because a
  data browser draws assets, not links;
- the step breaks of each gas style are the breaks the build measured
  (state/release.json), ascending and positive;
- every match value of the confidence and subsector styles holds sources
  (counted by the build), and every populated value is matched.

Without CI_LIGHT the same checks run against the sources file itself, so a
style that drifted from the data fails before publishing.

Run: python3 tests/test_styles.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
sys.path.insert(0, str(ROOT / "tools"))
import ct  # noqa: E402

state = json.loads((ROOT / "state" / "release.json").read_text())
light = os.environ.get("CI_LIGHT") == "1"
errors: list[str] = []


def layers(style: dict) -> list[dict]:
    return [layer for layer in style["layers"] if layer.get("source-layer")]


def match_values(expr) -> list:
    """The label values of a ["match", input, v1, out1, ..., fallback]."""
    return expr[2:-1:2]


def check_collection(coll_dir: Path) -> None:
    name = coll_dir.name
    collection = json.loads((coll_dir / "collection.json").read_text())
    assets = collection["assets"]
    styles = {k: a for k, a in assets.items() if "style" in a.get("roles", [])}
    defaults = [k for k, a in styles.items() if "default" in a["roles"]]
    if len(defaults) != 1:
        errors.append(f"{name}: {len(defaults)} default styles")
    on_disk = {p.name for p in (coll_dir / "styles").glob("*.json")}
    registered = {Path(a["href"]).name for a in styles.values()}
    if on_disk != registered:
        errors.append(f"{name}: style files {sorted(on_disk)} differ from style assets {sorted(registered)}")
    pmtiles = [link for link in collection["links"] if link.get("rel") == "pmtiles"]
    if len(pmtiles) != 1:
        errors.append(f"{name}: {len(pmtiles)} pmtiles links")
        return
    tiles_href, tile_layers = pmtiles[0]["href"], pmtiles[0]["pmtiles:layers"]
    # A data browser draws assets, not links: the tiles need a visual asset too.
    visual = [a for a in assets.values() if a.get("type") == "application/vnd.pmtiles"]
    if [a["href"] for a in visual] != [tiles_href] or "visual" not in visual[0].get("roles", []):
        errors.append(f"{name}: no visual PMTiles asset at {tiles_href}")
    elif not {"file:size", "file:checksum"} <= visual[0].keys():
        errors.append(f"{name}: the PMTiles asset has no file:size or file:checksum")
    facts = state["collections"].get(name)
    for key, asset in styles.items():
        style = json.loads((coll_dir / asset["href"]).read_text())
        for src in style["sources"].values():
            if src.get("url") != f"pmtiles://.{tiles_href}":
                errors.append(f"{name}/{key}: source url {src.get('url')} is not the collection's tiles")
        for layer in layers(style):
            if layer["source-layer"] not in tile_layers:
                errors.append(f"{name}/{key}: layer {layer['source-layer']} not in {tile_layers}")
        if facts is None:
            continue
        color = layers(style)[0]["paint"]["circle-color"]
        stem = Path(asset["href"]).stem
        gas = stem.replace("-", "_")
        if gas in ct.GASES:
            breaks = color[5::2]
            want = facts["sources"]["breaks"][gas]
            if breaks != want:
                errors.append(f"{name}/{key}: breaks {breaks} differ from the measured {want}")
            if breaks != sorted(breaks) or any(b <= 0 for b in breaks):
                errors.append(f"{name}/{key}: breaks not ascending and positive: {breaks}")
        elif stem == "confidence":
            counts = facts["sources"]["confidence_counts"]
            values = match_values(color)
            populated = {k for k in counts if k != "None"}
            if set(values) != populated:
                errors.append(f"{name}/{key}: matches {values}, the sources hold {sorted(populated)}")
        elif stem == "subsector":
            values = match_values(color)
            if set(values) != set(facts["sources"]["subsector_counts"]):
                errors.append(f"{name}/{key}: matches {values}, the sources hold "
                              f"{sorted(facts['sources']['subsector_counts'])}")
        if not light and gas in ct.GASES:
            check_data(coll_dir, name, gas, color)


def check_data(coll_dir: Path, name: str, gas: str, color: list) -> None:
    """Each step class of a gas style holds at least one source."""
    import duckdb

    path = coll_dir / f"{name}-sources.parquet"
    breaks = color[5::2]
    edges = [0, *breaks, float("inf")]
    con = duckdb.connect()
    for lo, hi in zip(edges, edges[1:]):
        n = con.execute(f"SELECT count(*) FROM read_parquet(?) WHERE {gas} >= ? AND {gas} < ?",
                        [str(path), lo, hi]).fetchone()[0]
        if n == 0:
            errors.append(f"{name}/{gas}: no source in the class [{lo}, {hi})")


checked = 0
for coll_path in sorted(CATALOG.glob("*/collection.json")):
    check_collection(coll_path.parent)
    checked += 1

if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)
print(f"OK: the styles of {checked} collections match the data they draw"
      + (" (state only; CI_LIGHT)" if light else ""))
