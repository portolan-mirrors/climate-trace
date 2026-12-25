#!/usr/bin/env python3
"""Every collection that has items publishes an items.parquet that mirrors them.

The mirror must be stac-geoparquet with stac_version, assets, bbox and
geometry columns, hold exactly one row per item JSON in the collection, use
absolute hrefs, and be registered as a collection asset with the
collection-mirror role and the checksum of the file on disk.

A single-file collection (city-boundaries) carries its data at collection
level and has no items (PORTO-CORE-017, rashid PTL-COL-001), so it needs no
mirror; this gate checks that such a collection really has no item links.
tools/stac.py writes the mirror from the item JSON, so this runs in CI too.

Run: python3 tests/test_items.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
sys.path.insert(0, str(ROOT / "tools"))
import catalog_def as cd  # noqa: E402

REQUIRED = {"id", "stac_version", "assets", "bbox", "geometry"}

try:
    import pyarrow.parquet as pq
except ImportError:
    print("error  pyarrow is not installed: pip install pyarrow")
    raise SystemExit(1)

errors: list[str] = []
with_items = without = 0
for coll_path in sorted(CATALOG.glob("*/collection.json")):
    coll_dir = coll_path.parent
    name = coll_dir.name
    collection = json.loads(coll_path.read_text())
    item_links = [link for link in collection.get("links", []) if link.get("rel") == "item"]
    mirror = coll_dir / "items.parquet"
    if not item_links:
        # The single-file exception: data at collection level, no items.
        if "data" not in collection.get("assets", {}):
            errors.append(f"{name}: no items and no collection-level data asset")
        if mirror.exists() or "items" in collection.get("assets", {}):
            errors.append(f"{name}: has an items mirror but no items")
        without += 1
        continue
    with_items += 1
    if not mirror.exists():
        errors.append(f"{name}: has items but items.parquet is missing (run tools/stac.py)")
        continue
    asset = collection.get("assets", {}).get("items", {})
    if "collection-mirror" not in asset.get("roles", []) or asset.get("href") != "./items.parquet":
        errors.append(f"{name}: no collection-mirror asset for ./items.parquet")
    if asset.get("type") != "application/vnd.apache.parquet":
        errors.append(f"{name}: items asset type is {asset.get('type')}")
    digest = "1220" + hashlib.sha256(mirror.read_bytes()).hexdigest()
    if asset.get("file:checksum") != digest:
        errors.append(f"{name}: items asset file:checksum does not match items.parquet")
    table = pq.read_table(mirror)
    missing = REQUIRED - set(table.column_names)
    if missing:
        errors.append(f"{name}: items.parquet lacks {sorted(missing)}")
        continue
    docs = []
    for link in item_links:
        path = (coll_dir / link["href"]).resolve()
        if not path.exists():
            errors.append(f"{name}: item link {link['href']} has no file")
            continue
        docs.append(json.loads(path.read_text()))
    ids = [d["id"] for d in docs]
    on_disk = {p.stem for p in coll_dir.glob("*/*.json") if p.stem == p.parent.name}
    if set(ids) != on_disk:
        errors.append(f"{name}: item links {sorted(set(ids))} differ from item files {sorted(on_disk)}")
    rows = table.column("id").to_pylist()
    if sorted(rows) != sorted(ids):
        errors.append(f"{name}: items.parquet ids {sorted(rows)} differ from the item JSON {sorted(ids)}")
    footer = pq.read_metadata(mirror).metadata or {}
    for key in (b"geo", b"stac-geoparquet"):
        if key not in footer:
            errors.append(f"{name}: items.parquet footer lacks {key.decode()} metadata")
    for row in table.select(["id", "assets", "stac_version"]).to_pylist():
        want = f"{cd.PUBLIC_BASE}/{name}/{row['id']}/{row['id']}.parquet"
        if row["assets"]["data"]["href"] != want:
            errors.append(f"{name}: items.parquet data href for {row['id']} is "
                          f"{row['assets']['data']['href']}, expected {want}")
        if not row["stac_version"]:
            errors.append(f"{name}: items.parquet row {row['id']} has no stac_version")
    if set(table.column("collection").to_pylist()) != {name}:
        errors.append(f"{name}: items.parquet rows name another collection")

if not with_items:
    errors.append("no collection with items found")
if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)
print(f"OK: {with_items} collections with items publish an items.parquet that mirrors them; "
      f"{without} single-file collection(s) carry data at collection level")
