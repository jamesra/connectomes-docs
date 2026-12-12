"""Check that a volume's stored volume positions (OData VolumeX, VolumeY) are all in one frame.

Every location is stored in its section's mosaic pixels (X, Y, MosaicShape); VolumeX, VolumeY and VolumeShape are a
copy mapped through the volume's default slice-to-volume transform when the location was last saved or refreshed.
This script maps each location again through every StosGroup in the volume's VikingXML and compares the result with
the stored copy: X, Y for points and circles, the first vertex of the shape for lines, polygons and curves (their
X, Y is 0 or a centre that is not mapped point for point).
A location whose stored position matches no group, or matches a group other than the one you expect, was written in
another frame (an older registration, or another default transform).

Read-only: it reads the public OData service and the VikingXML and .stos files Viking itself reads.

    python volume_frame_check.py --volume RC1 --sections 271,291
    python volume_frame_check.py --volume RC1 --out rc1_frames.csv

Only grid transforms (``GridTransform_double_2_2``, the kind Nornir writes for slice-to-volume groups) are read.
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass

import numpy as np
import requests

ODATA = "https://websvc.codepharm.net/{volume}/OData/"
FIRST_VERTEX = re.compile(r"\(\s*(-?[0-9.eE+-]+)\s+(-?[0-9.eE+-]+)")
CENTRED = "TypeCode eq 0 or TypeCode eq 1"  # points and circles: X, Y is the mapped point


@dataclass
class Grid:
    """A grid .stos: a regular lattice over the section's mosaic, each node paired with its volume position.
    Two triangles per cell (bottom-left, bottom-right, top-left; bottom-right, top-right, top-left), as Viking's
    ``GridTransformHelper.TrianglesForGrid`` builds them."""

    control: np.ndarray  # (h * w, 2) volume positions, x fastest
    w: int
    h: int
    width: float
    height: float

    @classmethod
    def parse(cls, text: str, spacing: float) -> "Grid | None":
        lines = text.splitlines()
        if len(lines) < 7:
            return None
        parts = lines[6].split()
        if not parts or parts[0].lower() != "gridtransform_double_2_2":
            return None
        values: dict[str, list[float]] = {}
        i = 1
        while i + 1 < len(parts):
            n = int(float(parts[i + 1]))
            values[parts[i]] = [float(v) for v in parts[i + 2 : i + 2 + n]]
            i += 2 + n
        vp, fp = values.get("vp", []), values.get("fp", [])
        if len(fp) < 7:
            return None
        w, h = int(round(fp[2])) + 1, int(round(fp[1])) + 1
        if len(vp) != 2 * w * h:
            return None
        return cls(np.array(vp).reshape(-1, 2) * spacing, w, h, fp[5] * spacing, fp[6] * spacing)

    def forward(self, pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Mosaic -> volume. Returns (points, inside); points outside the lattice are not mapped."""
        fx = pts[:, 0] / self.width * (self.w - 1)
        fy = pts[:, 1] / self.height * (self.h - 1)
        inside = (fx >= 0) & (fx <= self.w - 1) & (fy >= 0) & (fy <= self.h - 1)
        ix = np.clip(np.floor(fx).astype(int), 0, self.w - 2)
        iy = np.clip(np.floor(fy).astype(int), 0, self.h - 2)
        tx, ty = (fx - ix)[:, None], (fy - iy)[:, None]
        c = self.control
        bl, br = c[ix + iy * self.w], c[ix + 1 + iy * self.w]
        tl, tr = c[ix + (iy + 1) * self.w], c[ix + 1 + (iy + 1) * self.w]
        lower = (tx + ty) <= 1.0
        out = np.where(lower, bl + tx * (br - bl) + ty * (tl - bl), tr + (1 - tx) * (tl - tr) + (1 - ty) * (br - tr))
        return out, inside


class Identity:
    """The group's reference section: its mosaic is the volume."""

    def forward(self, pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return pts.copy(), np.ones(len(pts), dtype=bool)


class Group:
    """One StosGroup of the VikingXML; .stos files are fetched on first use."""

    def __init__(self, session: requests.Session, base: str, elem: ET.Element):
        self.name = elem.get("Name")
        self.session = session
        self.entries: dict[int, tuple[str, float]] = {}
        zip_attr = elem.get("zip")
        self.folder = base + "/" + (zip_attr[:-4] if zip_attr and zip_attr.lower().endswith(".zip") else "")
        self.zip_url = base + "/" + zip_attr if zip_attr else None
        self._zip: zipfile.ZipFile | None = None
        controls = set()
        for s in elem.iter("stos"):
            attrs = {k.lower(): v for k, v in s.attrib.items()}
            z = int(attrs["mappedsection"])
            self.entries.setdefault(z, (attrs["path"].replace("\\", "/"), float(attrs.get("pixelspacing", 1))))
            controls.add(int(attrs["controlsection"]))
        self.references = controls - set(self.entries)
        self._cache: dict[int, object] = {}

    def _text(self, path: str) -> str | None:
        r = self.session.get(f"{self.folder}/{path}", timeout=60)
        if r.ok:
            return r.text
        if self.zip_url:  # groups published only as a zip
            if self._zip is None:
                z = self.session.get(self.zip_url, timeout=300)
                z.raise_for_status()
                self._zip = zipfile.ZipFile(io.BytesIO(z.content))
            for name in (path, path.rsplit("/", 1)[-1]):
                if name in self._zip.namelist():
                    return self._zip.read(name).decode("utf-8", "replace")
        return None

    def transform(self, z: int):
        if z not in self._cache:
            if z in self.entries:
                path, spacing = self.entries[z]
                text = self._text(path)
                self._cache[z] = Grid.parse(text, spacing) if text else None
            else:
                self._cache[z] = Identity() if z in self.references else None
        return self._cache[z]


def parse_sections(text: str) -> list[int]:
    out: list[int] = []
    for part in text.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--volume", default="RC1", help="volume name in the OData address (default RC1)")
    ap.add_argument("--odata", help="OData root; default https://websvc.codepharm.net/<volume>/OData/")
    ap.add_argument("--vikingxml", help="the volume's VikingXML URL (the address Viking opens); "
                    "default https://storage2.connectomes.pitt.edu/<volume>_Crush/SliceToVolume.VikingXML")
    ap.add_argument("--sections", help="sections to check, e.g. 1-100,250; default every section with locations")
    ap.add_argument("--tolerance", type=float, default=2.0,
                    help="pixels between stored and fresh position still counted as the same frame (default 2)")
    ap.add_argument("--out", help="CSV of every location that matches no group or not the expected one")
    ap.add_argument("--expect", help="the group the positions should be in; default: DefaultStosGroup, "
                    "else the first group in the VikingXML")
    args = ap.parse_args(argv)

    session = requests.Session()
    session.headers["User-Agent"] = "connectomes-docs volume_frame_check"
    odata = args.odata or ODATA.format(volume=args.volume)
    xml_url = args.vikingxml or f"https://storage2.connectomes.pitt.edu/{args.volume}_Crush/SliceToVolume.VikingXML"

    root = ET.fromstring(session.get(xml_url, timeout=120).content)
    base = (root.get("path") or xml_url.rsplit("/", 1)[0]).rstrip("/")
    groups = [Group(session, base, g) for g in root.iter("StosGroup")]
    if not groups:
        print(f"No StosGroup in {xml_url}", file=sys.stderr)
        return 2
    expect = args.expect or root.get("DefaultStosGroup") or groups[0].name
    print(f"VikingXML groups: {', '.join(g.name for g in groups)}; expected frame: {expect}")

    if args.sections:
        sections = parse_sections(args.sections)
    else:
        r = session.get(odata + "Locations?$apply=groupby((Z),aggregate($count as N))", timeout=300)
        r.raise_for_status()
        sections = sorted(int(row["Z"]) for row in r.json()["value"])

    names = [g.name for g in groups]
    print(f"{'Z':>5} {'locations':>9} " + " ".join(f"{n[:20]:>20}" for n in names) + f" {'none':>6}  median px to {expect}")
    flagged: list[dict] = []
    totals = {n: 0 for n in names + ["none", "no transform"]}
    for z in sections:
        rows, mosaic, stored = [], [], []
        for which, fields in ((CENTRED, "X,Y,VolumeX,VolumeY"), (f"not ({CENTRED})", "MosaicShape,VolumeShape")):
            r = session.get(odata + f"Locations?$filter=Z eq {z} and ({which})"
                            f"&$select=ID,TypeCode,LastModified,{fields}", timeout=300)
            r.raise_for_status()
            for row in r.json()["value"]:
                if "X" in row:
                    m, v = (row["X"], row["Y"]), (row["VolumeX"], row["VolumeY"])
                else:
                    mw = FIRST_VERTEX.search((row.get("MosaicShape") or {}).get("Geometry", {}).get("WellKnownText", ""))
                    vw = FIRST_VERTEX.search((row.get("VolumeShape") or {}).get("Geometry", {}).get("WellKnownText", ""))
                    if not (mw and vw):
                        continue
                    m, v = tuple(map(float, mw.groups())), tuple(map(float, vw.groups()))
                rows.append(row)
                mosaic.append(m)
                stored.append(v)
        if not rows:
            continue
        mosaic = np.array(mosaic, dtype=float)
        stored = np.array(stored, dtype=float)
        dist = np.full((len(rows), len(groups)), np.inf)
        for j, g in enumerate(groups):
            t = g.transform(z)
            if t is None:
                continue
            fresh, inside = t.forward(mosaic)
            d = np.hypot(*(fresh - stored).T)
            dist[:, j] = np.where(inside, d, np.inf)
        if np.isinf(dist).all():
            totals["no transform"] += len(rows)
            print(f"{z:>5} {len(rows):>9}  no group has a transform for this section")
            continue
        best = dist.argmin(axis=1)
        ok = dist[np.arange(len(rows)), best] <= args.tolerance
        counts = [int(((best == j) & ok).sum()) for j in range(len(groups))]
        none = int((~ok).sum())
        for n, c in zip(names, counts):
            totals[n] += c
        totals["none"] += none
        e = names.index(expect) if expect in names else 0
        finite = dist[:, e][np.isfinite(dist[:, e])]
        median = f"{np.median(finite):.1f}" if len(finite) else "-"
        print(f"{z:>5} {len(rows):>9} " + " ".join(f"{c:>20}" for c in counts) + f" {none:>6}  {median}")
        for i, row in enumerate(rows):
            if not ok[i] or best[i] != e:
                flagged.append({
                    "ID": row["ID"], "Z": z, "TypeCode": row["TypeCode"],
                    "MosaicX": mosaic[i, 0], "MosaicY": mosaic[i, 1], "StoredVolumeX": stored[i, 0],
                    "StoredVolumeY": stored[i, 1], "LastModified": row["LastModified"],
                    "Frame": names[best[i]] if ok[i] else "none",
                    **{f"px_to_{n}": (round(float(dist[i, j]), 1) if np.isfinite(dist[i, j]) else "")
                       for j, n in enumerate(names)},
                })

    print("Totals: " + ", ".join(f"{k} {v}" for k, v in totals.items()))
    print(f"Locations not in {expect}: {len(flagged)}")
    if args.out and flagged:
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(flagged[0]))
            writer.writeheader()
            writer.writerows(flagged)
        print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
