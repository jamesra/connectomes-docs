"""Merge writers' manifest-entry files into media/manifest.json; refuses if a round-trip would reflow the file.

Usage: python merge_manifest.py [--manifest <path>] <entries.json> [<entries.json> ...]

Each entries file is either {"<media path>": {...}} or {"files": {...}}; every entry needs output_sha256 and the
release_tag the main session assigned. The manifest defaults to this repo's media/manifest.json.
"""
import json
import os
import sys

args = sys.argv[1:]
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "media", "manifest.json")
if args[:1] == ["--manifest"]:
    p, args = args[1], args[2:]
if not args:
    sys.exit(__doc__)
raw = open(p, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in raw else "\n"
m = json.loads(raw)


def dump(o):
    return json.dumps(o, indent=2, ensure_ascii=True).replace("\n", nl) + nl


if dump(m) != raw and dump(m).rstrip() != raw.rstrip():
    sys.exit("manifest is not plain indent=2 JSON; merge by hand")
m["files"].pop("files", None)
for f in args:
    e = json.load(open(f, encoding="utf-8"))
    e = e.get("files", e)
    for k, v in e.items():
        if "output_sha256" not in v:
            sys.exit(f"{k}: no output_sha256")
        if "release_tag" not in v:
            sys.exit(f"{k}: no release_tag")
        m["files"][k] = v
        print("merged", k)
open(p, "w", encoding="utf-8", newline="").write(dump(m) if raw.endswith(nl) else dump(m).rstrip())
