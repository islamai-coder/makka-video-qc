#!/usr/bin/env python3
"""Check the production pack's local integrity; this is not video QC."""
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def read_json(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def require(condition, description):
    if not condition:
        raise ValueError(description)


def main():
    manifest = read_json("assets.json")
    require(manifest["version"] == 1 and manifest["root"] == "production/", "bad manifest version/root")
    known = {}
    filenames = set()
    for asset in manifest["assets"]:
        key, file = asset["id"], asset["file"]
        require(re.fullmatch(r"[a-z][a-z0-9_]*", key), f"invalid asset ID: {key}")
        require(Path(file).name == file and file not in {"", ".", ".."}, f"bad asset path: {file}")
        require(key not in known and file not in filenames, f"duplicate asset: {key}")
        path = HERE / file
        require(path.is_file() and not path.is_symlink(), f"missing or symlinked asset: {file}")
        data = path.read_bytes()
        require(len(data) == asset["bytes"], f"unexpected size: {file}")
        require(hashlib.sha256(data).hexdigest() == asset["sha256"], f"asset changed: {file}")
        known[key] = asset
        filenames.add(file)
    require({"maared", "mostafa", "om_ahmed", "uncle_salah", "shop_day", "shop_night",
             "shop_inside", "shop_sign_night", "shop_red_sign", "logo", "card_original",
             "card_gold", "kufi", "kufi_license"} <= known.keys(), "required core asset missing")
    require(all(known[x]["usage"] == "archive_only" for x in ("card_gold", "card_original")),
            "historical cards must remain marked archive_only")

    for example in ("episode.template.json", "episode.example.json"):
        episode = read_json(example)
        require(episode["version"] == 1 and episode["state"] == "PLAN_ONLY", f"bad state: {example}")
        require(not any(episode["gates"].values()), f"packaged plans cannot carry approvals: {example}")
        require(not episode["claims"], f"packaged plan contains a commercial claim: {example}")
        for person in episode["cast"]:
            require(person["reference_id"] in known, f"unknown cast reference: {person}")
        ids = set()
        previous_end = 0
        for shot in episode["shots"]:
            key = shot["id"]
            require(re.fullmatch(r"S[0-9]{2}-[A-Z]", key) and key not in ids, f"invalid/duplicate shot: {key}")
            start, end = shot["start_ms"], shot["end_ms"]
            require(type(start) is int and type(end) is int and start == previous_end and start < end,
                    f"gap/overlap/invalid time: {key}")
            require(set(shot["reference_ids"]) <= known.keys(), f"unknown shot reference: {key}")
            require(all(known[x]["usage"] != "archive_only" for x in shot["reference_ids"]),
                    f"archived artwork used as a shot asset: {key}")
            ids.add(key)
            previous_end = end
        if ids:
            require(previous_end == episode["output"]["duration_ms"], f"duration drift: {example}")

    docs = sorted(HERE.glob("*.md")) + [ROOT / "START_HERE.md"]
    checked_links = 0
    for doc in docs:
        for href in re.findall(r"\]\(([^\s)]+)\)", doc.read_text(encoding="utf-8")):
            target = urlsplit(href)
            if target.scheme or not target.path:
                continue
            dest = (doc.parent / unquote(target.path)).resolve()
            require(ROOT in dest.parents and dest.is_file(), f"bad relative link in {doc.name}: {href}")
            checked_links += 1
    print(f"OK: {len(known)} assets, {checked_links} local links, episode template and worked example")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError) as err:
        print(f"Production pack invalid: {err}", file=sys.stderr)
        sys.exit(1)
