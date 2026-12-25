#!/usr/bin/env python3
"""Change detection and state merging for the weekly sync.

    python3 tools/sync.py probe            # what is due, as JSON; no data read
    python3 tools/sync.py merge DIR        # merge build fragments into state
    python3 tools/sync.py changed OLD NEW  # data files whose rows changed

probe lists the public upstream bucket (no credentials, a few LIST
requests, no download):

1. the release prefixes at the root (v5.10.0/, v5.14.0/, ...);
2. for each release newer than the one in state/release.json, whether it
   publishes static sector packages under <v>/sector_packages/<gas>/;
3. the packages of the recorded release, and its geometries.gpkg.zip, by
   ETag and size.

Due: every collection when a newer release has the full set of packages
(a release revises every past month); else each sector whose recorded
packages changed ETag or size, and city-boundaries if its GeoPackage did.
A newer release without packages (Climate TRACE moved releases after
v5.10.0 to an on-request download) is reported as a notice and changes
nothing.

merge folds the fragments that build.py --state-out wrote on each runner
into state/release.json, file by file: a file whose row hash matches its
recorded facts keeps them, because `changed` did not list it for upload.
A sector with no changed file keeps its `built` time, so a rebuild that
changed nothing publishes nothing. A new release must bring every
collection.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ct  # noqa: E402

ROOT = HERE.parent
STATE = ROOT / "state" / "release.json"
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
USER_AGENT = "portolan-mirrors-climate-trace-sync (+https://github.com/portolan-mirrors/climate-trace)"


def list_bucket(prefix: str = "", delimiter: str = "") -> tuple[list[dict], list[str]]:
    """ListObjectsV2 on the public bucket: (objects, common prefixes)."""
    objects, prefixes, token = [], [], None
    while True:
        query = {"list-type": "2", "prefix": prefix}
        if delimiter:
            query["delimiter"] = delimiter
        if token:
            query["continuation-token"] = token
        url = f"{ct.LIST_URL}/?{urllib.parse.urlencode(query)}"
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as resp:
            root = ET.fromstring(resp.read())
        for c in root.findall("s3:Contents", NS):
            objects.append({"key": c.findtext("s3:Key", namespaces=NS),
                            "etag": c.findtext("s3:ETag", namespaces=NS).strip('"'),
                            "size": int(c.findtext("s3:Size", namespaces=NS))})
        prefixes += [p.findtext("s3:Prefix", namespaces=NS) for p in root.findall("s3:CommonPrefixes", NS)]
        if root.findtext("s3:IsTruncated", namespaces=NS) != "true":
            return objects, prefixes
        token = root.findtext("s3:NextContinuationToken", namespaces=NS)


def version_key(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v[1:].split("."))


def releases() -> list[str]:
    _, prefixes = list_bucket(delimiter="/")
    out = [p.rstrip("/") for p in prefixes if re.fullmatch(r"v\d+\.\d+\.\d+/", p)]
    return sorted(out, key=version_key)


def packages(version: str) -> dict[str, dict]:
    """key -> {etag, size} of the greenhouse-gas sector packages of a release."""
    out = {}
    for gas in ct.GASES:
        objects, _ = list_bucket(prefix=f"{version}/sector_packages/{gas}/")
        out.update({o["key"]: o for o in objects})
    return out


def complete(version: str, listing: dict[str, dict]) -> bool:
    return all(ct.package_key(version, g, s) in listing for g in ct.GASES for s in ct.SECTORS)


def probe(state: dict) -> dict:
    recorded = state.get("version")
    notices = []
    result = {"version": recorded, "due": [], "reason": {}, "notices": notices}
    newer = [v for v in releases() if recorded is None or version_key(v) > version_key(recorded)]
    for v in reversed(newer):
        listing = packages(v)
        if complete(v, listing):
            result["version"] = v
            result["due"] = [*ct.SECTORS, "city-boundaries"]
            result["reason"] = {c: f"new release {v}" for c in result["due"]}
            break
        if listing:
            notices.append(f"{v} publishes only part of the sector packages; waiting for the full set")
        else:
            notices.append(f"{v} exists upstream but publishes no static sector packages "
                           "(Climate TRACE offers newer releases as an on-request download); nothing to mirror")
    if result["due"] or recorded is None:
        if recorded is None:
            raise SystemExit("state/release.json records no release: run tools/build.py once by hand")
        return result
    listing = packages(recorded)
    for sector, facts in state["collections"].items():
        for gas in ct.GASES:
            key = ct.package_key(recorded, gas, sector)
            now = listing.get(key)
            was = facts["packages"][gas]
            if now is None:
                notices.append(f"{key} has gone upstream; {sector} stays at its last version")
            elif (now["etag"], now["size"]) != (was["etag"], was["size"]):
                result["due"].append(sector)
                result["reason"][sector] = f"{key} changed (ETag {was['etag']} -> {now['etag']})"
                break
    gpkg_key = f"{recorded}/reference/geometries.gpkg.zip"
    objects, _ = list_bucket(prefix=gpkg_key)
    now = next((o for o in objects if o["key"] == gpkg_key), None)
    was = state["cities"]["package"]
    if now is not None and (now["etag"], now["size"]) != (was["etag"], was["size"]):
        result["due"].append("city-boundaries")
        result["reason"]["city-boundaries"] = f"{gpkg_key} changed"
    return result


def fold_sector(old: dict | None, new: dict) -> tuple[dict, bool]:
    """Merge one rebuilt sector into its recorded facts, file by file.

    A subsector file whose row hash is unchanged keeps its recorded facts,
    because the runner did not upload it (its bytes may differ, its rows do
    not). The sources file and the tiles go together on the sources hash.
    Returns the merged facts and whether anything changed.
    """
    if old is None:
        return new, True
    out = json.loads(json.dumps(new))
    changed = set(old["subsectors"]) != set(new["subsectors"])
    for sub, f in new["subsectors"].items():
        if sub in old["subsectors"] and old["subsectors"][sub]["hash"] == f["hash"]:
            out["subsectors"][sub] = old["subsectors"][sub]
        else:
            changed = True
    if old["sources"]["hash"] == new["sources"]["hash"] and old.get("summary_year") == new.get("summary_year"):
        out["sources"], out["tiles"] = old["sources"], old["tiles"]
    else:
        changed = True
    if not changed:
        out["built"] = old["built"]
    return out, changed


def merge(state: dict, fragments: list[dict]) -> tuple[dict, list[str]]:
    """Fold build fragments into state. Returns the new state and the
    collections whose content changed."""
    versions = {f["version"] for f in fragments}
    if len(versions) != 1:
        raise SystemExit(f"fragments disagree on the release: {sorted(versions)}")
    version = versions.pop()
    new_release = version != state.get("version")
    out = json.loads(json.dumps(state))
    out["version"] = version
    changed = []
    seen = set()
    for frag in fragments:
        for sector, facts in frag.get("collections", {}).items():
            seen.add(sector)
            old = None if new_release else state["collections"].get(sector)
            out["collections"][sector], moved = fold_sector(old, facts)
            if moved:
                changed.append(sector)
        if "cities" in frag:
            seen.add("city-boundaries")
            old = None if new_release else state.get("cities")
            if old is not None and old["hash"] == frag["cities"]["hash"]:
                out["cities"] = {**old, "package": frag["cities"]["package"]}
            else:
                out["cities"] = frag["cities"]
                changed.append("city-boundaries")
        if "documents" in frag:
            out["documents"] = frag["documents"]
    if new_release:
        missing = {*ct.SECTORS, "city-boundaries"} - seen
        if missing:
            raise SystemExit(f"new release {version} but no fragment for {sorted(missing)}")
    if changed:
        out["built"] = max(f["built"] for f in fragments)
    return out, changed


def data_files(state: dict) -> dict[str, str]:
    """Path under catalog/ -> content hash of every data file the state
    records. The tiles go with the sources file they are drawn from."""
    out = {}
    for sector, facts in state.get("collections", {}).items():
        for sub, f in facts["subsectors"].items():
            out[f"{sector}/{sub}/{sub}.parquet"] = f["hash"]
        key = f"{facts['sources']['hash']}:{facts.get('summary_year')}"
        out[f"{sector}/{sector}-sources.parquet"] = key
        out[f"{sector}/{sector}.pmtiles"] = key
    if "cities" in state:
        out["city-boundaries/city-boundaries.parquet"] = state["cities"]["hash"]
        out["city-boundaries/city-boundaries.pmtiles"] = state["cities"]["hash"]
    return out


def changed_files(old: dict, new: dict) -> list[str]:
    """Data files of new whose content differs from old: what to upload.
    Everything when the release differs."""
    after = data_files(new)
    if old.get("version") != new.get("version"):
        return sorted(after)
    before = data_files(old)
    return sorted(p for p, c in after.items() if before.get(p) != c)


def expected_objects(state: dict) -> dict[str, tuple[int, str]]:
    """Path under catalog/ -> (size, ETag) of every data file the state
    records, as tools/publish.py or the promotion leaves it in the bucket."""
    out = {}
    for sector, facts in state.get("collections", {}).items():
        for sub, f in facts["subsectors"].items():
            out[f"{sector}/{sub}/{sub}.parquet"] = (f["size"], f["etag"])
        out[f"{sector}/{sector}-sources.parquet"] = (facts["sources"]["size"], facts["sources"]["etag"])
        out[f"{sector}/{sector}.pmtiles"] = (facts["tiles"]["size"], facts["tiles"]["etag"])
    if "cities" in state:
        c = state["cities"]
        out["city-boundaries/city-boundaries.parquet"] = (c["size"], c["etag"])
        out["city-boundaries/city-boundaries.pmtiles"] = (c["tiles"]["size"], c["tiles"]["etag"])
    return out


def bucket_client():
    """(client, bucket, prefix) for write_prefix in catalog.publish.yaml,
    with the PUBLISH_* overrides tools/publish.py honours."""
    import publish

    config = publish.load_config()
    bucket, prefix = publish.split_s3_uri(config["write_prefix"])
    return publish.s3_client(publish.aws_session(config), config), bucket, prefix


def object_key(prefix: str, path: str) -> str:
    """The bucket key of a path under catalog/, as tools/publish.py builds it."""
    return f"{prefix}/{path}" if prefix else path


def head(client, bucket: str, key: str) -> tuple[int, str] | None:
    """(size, ETag) of an object, None when it does not exist. Any other
    error is raised: an unreadable object is not an absent one."""
    from botocore.exceptions import ClientError

    try:
        r = client.head_object(Bucket=bucket, Key=key)
    except ClientError as exc:
        if exc.response.get("Error", {}).get("Code") in ("404", "NoSuchKey", "NotFound"):
            return None
        raise
    return r["ContentLength"], r["ETag"].strip('"')


def verify(state: dict, staged_run: str | None = None, conn=None) -> list[str]:
    """Every data file the state records, checked by size and ETag against
    the live bucket, or, with staged_run, against the bucket as it will be
    once that run's staged files are promoted. Returns the mismatches."""
    expected = expected_objects(state)
    if not expected:
        raise SystemExit("the state records no data files; nothing to verify against")
    client, bucket, prefix = conn or bucket_client()
    problems = []
    for path, want in sorted(expected.items()):
        got = None
        if staged_run:
            got = head(client, bucket, object_key(prefix, f"_staging/{staged_run}/{path}"))
        if got is None:
            got = head(client, bucket, object_key(prefix, path))
        if got is None:
            problems.append(f"{path}: not in the bucket")
        elif got != want:
            problems.append(f"{path}: the bucket holds {got[0]} bytes, ETag {got[1]}; "
                            f"the state records {want[0]} bytes, ETag {want[1]}")
    return problems


def promote(state: dict, run: str, paths: list[str], conn=None) -> None:
    """Copy each staged file onto its live path (server-side), then confirm
    the live object is the one the state records. A path whose staged copy
    is gone counts as done only if the live object already matches."""
    import publish

    client, bucket, prefix = conn or bucket_client()
    want = expected_objects(state)
    for path in paths:
        if path not in want:
            raise SystemExit(f"{path}: staged but not a data file of the merged state")
        live = object_key(prefix, path)
        staged = object_key(prefix, f"_staging/{run}/{path}")
        if head(client, bucket, live) == want[path]:
            print(f"already promoted: {path}")
            continue
        source = head(client, bucket, staged)
        if source is None:
            raise SystemExit(f"{path}: no staged copy, and the live object is not the recorded one")
        if source != want[path]:
            raise SystemExit(f"{path}: the staged copy is {source}, the state records {want[path]}")
        client.copy({"Bucket": bucket, "Key": staged}, bucket, live, Config=publish.transfer_config())
        if head(client, bucket, live) != want[path]:
            raise SystemExit(f"{path}: the live object after the copy is not the recorded one")
        print(f"promoted: {path}")


ALL = [*ct.SECTORS, "city-boundaries"]


def decide(result: dict, state: dict, force: bool, only: str | None) -> dict:
    """Apply --force and --only to a probe result.

    --force makes every collection due, whatever the probe found. --only
    narrows the due list, but never across a release transition: a new
    release must rebuild every collection together (the merge refuses
    anything less), so a restricted probe of one fails here, before any
    runner uploads data.
    """
    if force:
        result["reason"] = {c: result["reason"].get(c, "forced") for c in ALL}
        result["due"] = list(ALL)
    if only:
        wanted = set(only.split(","))
        unknown = wanted - set(ALL)
        if unknown:
            raise SystemExit(f"--only names unknown collections: {sorted(unknown)}")
        if result["version"] != state.get("version") and result["due"]:
            raise SystemExit(f"{result['version']} is a new release (the state records {state.get('version')}); "
                             "it rebuilds every collection, so --only cannot narrow it")
        result["due"] = [c for c in result["due"] if c in wanted]
        result["reason"] = {c: r for c, r in result["reason"].items() if c in wanted}
    return result


def github_output(name: str, value: str) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a") as fh:
            fh.write(f"{name}={value}\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe", help="list what is due")
    p.add_argument("--force", action="store_true", help="report every collection due")
    p.add_argument("--only", help="comma-separated collections to consider (default: all)")
    m = sub.add_parser("merge", help="merge build fragments into state/release.json")
    m.add_argument("fragments", type=Path, help="directory of *.json fragments")
    v = sub.add_parser("verify", help="check every recorded data file in the bucket by size and ETag")
    v.add_argument("--staged", metavar="RUN_ID", help="as if this run's staged files were promoted")
    pr = sub.add_parser("promote", help="copy a run's staged data files onto their live paths")
    pr.add_argument("run", help="the run id of _staging/<run id>/")
    pr.add_argument("paths", type=Path, help="file listing the paths under catalog/ to promote")
    c = sub.add_parser("changed", help="data files whose content differs between two states")
    c.add_argument("old", type=Path)
    c.add_argument("new", type=Path)
    args = ap.parse_args(argv)
    state = json.loads(STATE.read_text()) if STATE.exists() else {"collections": {}}

    if args.cmd == "probe":
        result = decide(probe(state), state, args.force, args.only)
        print(json.dumps(result, indent=1))
        github_output("due", json.dumps(result["due"]))
        github_output("changed", "true" if result["due"] else "false")
        github_output("version", result["version"])
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a") as fh:
                fh.write(f"### Climate TRACE probe\n\nRecorded release: `{state.get('version')}`. "
                         f"Due: {', '.join(result['due']) or 'nothing'}.\n\n")
                for c, why in result["reason"].items():
                    fh.write(f"- {c}: {why}\n")
                for n in result["notices"]:
                    fh.write(f"- notice: {n}\n")
        return 0
    if args.cmd == "merge":
        frags = [json.loads(p.read_text()) for p in sorted(args.fragments.rglob("*.json"))]
        if not frags:
            raise SystemExit(f"no fragments under {args.fragments}")
        new, changed = merge(state, frags)
        STATE.write_text(json.dumps(new, indent=1, sort_keys=True) + "\n")
        print(json.dumps({"changed": changed}))
        github_output("changed", json.dumps(changed))
        return 0
    if args.cmd == "verify":
        problems = verify(state, args.staged)
        for line in problems:
            print(f"error  {line}")
        if problems:
            return 1
        print("OK: every data file the state records is in the bucket"
              + (f" (with the files staged by run {args.staged})" if args.staged else ""))
        return 0
    if args.cmd == "promote":
        paths = [p for p in args.paths.read_text().split() if p]
        promote(state, args.run, paths)
        return 0
    old = json.loads(args.old.read_text())
    new = json.loads(args.new.read_text())
    print("\n".join(changed_files(old, new)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
