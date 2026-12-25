#!/usr/bin/env python3
"""Offline tests of the sync decisions in tools/sync.py.

The upstream listing is replaced by fixtures, so nothing touches the
network. Covered: a quiet week does nothing; a newer release with every
package makes every collection due; a newer release without packages is a
notice only; a republished package makes only its sector due; merge keeps
the recorded facts of unchanged files, takes changed ones, refuses a
partial new release; and `changed` lists only files whose rows changed.

Run: python3 tests/test_sync_tool.py
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ct  # noqa: E402
import sync  # noqa: E402

V = "v5.10.0"
errors: list[str] = []


def check(cond: bool, what: str) -> None:
    if not cond:
        errors.append(what)


def sector_facts(tag: str) -> dict:
    return {
        "packages": {g: {"etag": f"e-{g}", "size": 10} for g in ct.GASES},
        "subsectors": {"a": {"hash": f"ha{tag}", "checksum": f"ca{tag}"},
                       "b": {"hash": "hb", "checksum": "cb"}},
        "sources": {"hash": f"hs{tag}", "checksum": f"cs{tag}"},
        "tiles": {"checksum": f"ct{tag}"},
        "summary_year": 2025,
        "built": f"2026-01-0{len(tag) + 1}T00:00:00Z",
    }


STATE = {
    "version": V,
    "built": "2026-01-01T00:00:00Z",
    "collections": {s: sector_facts("") for s in ct.SECTORS},
    "cities": {"hash": "hc", "checksum": "cc", "tiles": {"checksum": "tc"},
               "package": {"etag": "g", "size": 5}, "built": "2026-01-01T00:00:00Z"},
}


def fake_listing(versions: list[str], packages: dict[str, dict], gpkg: dict | None):
    def list_bucket(prefix: str = "", delimiter: str = ""):
        if delimiter:
            return [], [f"{v}/" for v in versions] + ["latest/", "raster/"]
        if prefix.endswith("geometries.gpkg.zip"):
            return ([{"key": prefix, **gpkg}] if gpkg else []), []
        return [{"key": k, **o} for k, o in packages.items() if k.startswith(prefix)], []
    return list_bucket


def recorded_packages(version: str = V, change: str | None = None) -> dict[str, dict]:
    out = {}
    for s in ct.SECTORS:
        for g in ct.GASES:
            etag = "new" if (s == change and g == "ch4") else f"e-{g}"
            out[ct.package_key(version, g, s)] = {"etag": etag, "size": 10}
    return out


def run_probe(versions, packages, gpkg={"etag": "g", "size": 5}):
    sync.list_bucket = fake_listing(versions, packages, gpkg)
    return sync.probe(copy.deepcopy(STATE))


# A quiet week.
r = run_probe([V], recorded_packages())
check(r["due"] == [] and r["version"] == V, f"quiet week: {r}")

# A newer release without static packages is a notice only.
r = run_probe([V, "v5.14.0"], recorded_packages())
check(r["due"] == [] and any("v5.14.0" in n for n in r["notices"]), f"release without packages: {r}")

# A newer release with every package: everything is due.
pk = {**recorded_packages(), **recorded_packages("v5.15.0")}
r = run_probe([V, "v5.14.0", "v5.15.0"], pk)
check(r["version"] == "v5.15.0" and set(r["due"]) == {*ct.SECTORS, "city-boundaries"}, f"new release: {r}")

# A newer release with only some packages waits.
partial = {k: v for k, v in recorded_packages("v5.15.0").items() if "/power.zip" in k}
r = run_probe([V, "v5.15.0"], {**recorded_packages(), **partial})
check(r["due"] == [] and any("part" in n for n in r["notices"]), f"partial release: {r}")

# One republished package: only its sector.
r = run_probe([V], recorded_packages(change="waste"))
check(r["due"] == ["waste"], f"republished waste: {r}")

# A republished GeoPackage: only the cities.
r = run_probe([V], recorded_packages(), gpkg={"etag": "g2", "size": 5})
check(r["due"] == ["city-boundaries"], f"republished gpkg: {r}")

# decide: --force covers every collection even when the probe found one
# change; --only narrows a same-release run and refuses a new release.
base = lambda: {"version": V, "due": ["waste"], "reason": {"waste": "package changed"}, "notices": []}  # noqa: E731
r = sync.decide(base(), STATE, force=True, only=None)
check(set(r["due"]) == set(sync.ALL) and r["reason"]["waste"] == "package changed", f"force: {r}")
r = sync.decide(base(), STATE, force=True, only="power")
check(r["due"] == ["power"], f"force with only=power: {r}")
r = sync.decide(base(), STATE, force=False, only="power")
check(r["due"] == [], f"only=power, waste changed: {r}")
new_release = {"version": "v5.15.0", "due": list(sync.ALL), "reason": {}, "notices": []}
try:
    sync.decide(new_release, STATE, force=False, only="power")
    errors.append("--only narrowed a new release")
except SystemExit:
    pass
try:
    sync.decide(base(), STATE, force=False, only="nonsense")
    errors.append("--only accepted an unknown collection")
except SystemExit:
    pass

# merge: an unchanged rebuild keeps the recorded facts and built time.
frag = {"version": V, "built": "2026-02-01T00:00:00Z", "collections": {"power": sector_facts("")}}
frag["collections"]["power"]["subsectors"]["a"]["checksum"] = "other-bytes"
frag["collections"]["power"]["built"] = "2026-02-01T00:00:00Z"
new, changed = sync.merge(copy.deepcopy(STATE), [frag])
check(changed == [], f"unchanged merge reported {changed}")
check(new["collections"]["power"]["subsectors"]["a"]["checksum"] == "ca", "unchanged file lost its recorded checksum")
check(new["collections"]["power"]["built"] == STATE["collections"]["power"]["built"], "unchanged sector got a new built")
check(new["built"] == STATE["built"], "unchanged merge moved the root built time")

# merge: one changed subsector replaces only that file's facts.
frag = {"version": V, "built": "2026-02-01T00:00:00Z", "collections": {"power": sector_facts("x")}}
frag["collections"]["power"]["sources"] = dict(STATE["collections"]["power"]["sources"])
new, changed = sync.merge(copy.deepcopy(STATE), [frag])
check(changed == ["power"], f"changed merge reported {changed}")
check(new["collections"]["power"]["subsectors"]["a"]["hash"] == "hax", "changed file not taken")
check(new["collections"]["power"]["sources"]["checksum"] == "cs", "unchanged sources file not kept")

# merge: a new release must bring every collection.
frag = {"version": "v5.15.0", "built": "2026-02-01T00:00:00Z", "collections": {"power": sector_facts("")}}
try:
    sync.merge(copy.deepcopy(STATE), [frag])
    errors.append("a partial new release merged")
except SystemExit:
    pass

# changed: only files whose rows changed; everything on a new release.
newer = copy.deepcopy(STATE)
newer["collections"]["waste"]["subsectors"]["b"]["hash"] = "hb2"
check(sync.changed_files(STATE, newer) == ["waste/b/b.parquet"], f"changed: {sync.changed_files(STATE, newer)}")
newer["collections"]["waste"]["sources"]["hash"] = "hs2"
check(set(sync.changed_files(STATE, newer)) == {"waste/b/b.parquet", "waste/waste-sources.parquet",
                                                 "waste/waste.pmtiles"}, "sources change must carry its tiles")
fragment = {"version": "v5.15.0", "collections": {"power": sector_facts("")}}
check(len(sync.changed_files(STATE, fragment)) == 4, "a new release must upload every file of the fragment")

# verify and promote against a fake bucket.
try:
    from botocore.exceptions import ClientError
except ImportError:  # botocore absent: verify/promote cannot run anyway
    ClientError = None

if ClientError is not None:
    class FakeS3:
        def __init__(self, objects):
            self.objects = dict(objects)

        def head_object(self, Bucket, Key):
            if Key not in self.objects:
                raise ClientError({"Error": {"Code": "404"}}, "HeadObject")
            size, etag = self.objects[Key]
            return {"ContentLength": size, "ETag": f'"{etag}"'}

        def copy(self, source, bucket, key, Config=None):
            self.objects[key] = self.objects[source["Key"]]

    small = {"collections": {}, "cities": {"size": 5, "etag": "c1", "tiles": {"size": 6, "etag": "t1"}}}
    live = {"p/city-boundaries/city-boundaries.parquet": (5, "c0"),
            "p/city-boundaries/city-boundaries.pmtiles": (6, "t1"),
            "p/_staging/9/city-boundaries/city-boundaries.parquet": (5, "c1")}
    fake = FakeS3(live)
    check(len(sync.verify(small, conn=(fake, "b", "p"))) == 1, "verify missed a live ETag mismatch")
    check(sync.verify(small, "9", conn=(fake, "b", "p")) == [], "verify ignored the staged overlay")
    sync.promote(small, "9", ["city-boundaries/city-boundaries.parquet"], conn=(fake, "b", "p"))
    check(sync.verify(small, conn=(fake, "b", "p")) == [], "promotion did not reach the live path")
    # A re-run after the staged copy is gone: done, since the live copy matches.
    del fake.objects["p/_staging/9/city-boundaries/city-boundaries.parquet"]
    sync.promote(small, "9", ["city-boundaries/city-boundaries.parquet"], conn=(fake, "b", "p"))
    # Gone and not matching: refuse.
    fake.objects["p/city-boundaries/city-boundaries.parquet"] = (5, "c0")
    try:
        sync.promote(small, "9", ["city-boundaries/city-boundaries.parquet"], conn=(fake, "b", "p"))
        errors.append("promote accepted a missing staged copy over a stale live object")
    except SystemExit:
        pass
    # A staged copy that is not the recorded file: refuse before copying.
    fake.objects["p/_staging/9/city-boundaries/city-boundaries.parquet"] = (5, "wrong")
    try:
        sync.promote(small, "9", ["city-boundaries/city-boundaries.parquet"], conn=(fake, "b", "p"))
        errors.append("promote copied a staged object that is not the recorded one")
    except SystemExit:
        pass

    # A bare-bucket write_prefix has no leading slash in its keys.
    bare = FakeS3({"city-boundaries/city-boundaries.parquet": (5, "c1"),
                   "city-boundaries/city-boundaries.pmtiles": (6, "t1")})
    check(sync.verify(small, conn=(bare, "b", "")) == [], "verify built keys wrong for a bare bucket")
    try:
        sync.verify({"collections": {}}, conn=(bare, "b", ""))
        errors.append("verify passed a state with no data files")
    except SystemExit:
        pass

if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)
print("OK: the sync probe, merge and changed-file decisions behave as documented")
