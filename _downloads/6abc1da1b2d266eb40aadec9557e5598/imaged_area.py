"""A section's imaged area: where its tiles are, in the mosaic Viking shows the section with.

Read-only helpers shared by the annotator how-tos that compare annotations with the tiles of a section:

- ``mosaic_urls(volume_xml)``: section number -> URL of the mosaic Viking shows it with (the transform marked
  ``UseForVolume``, or the section's first transform if none is).
- ``imaged_area(url)``: the union of the tiles' outlines in that mosaic (each tile's outline is the hull of its grid or
  mesh points). The mosaic file is kept in ``mosaics/`` so the next run is quick.
- ``outline_and_holes(area)``: the imaged area with its holes filled, and the holes of missing tiles inside it.
- ``location_shape(location, wkt)``: a location record as a shape in mosaic space (point, circle, outline or line).
- ``to_volume(transform, shape)``: a shape mapped into volume space through a transform with ``forward(points)``
  (``volume_frame_check.Group.transform(z)``), vertex by vertex.

Annotations and tiles are both stored in the section's mosaic space, so ``imaged_area`` and ``location_shape`` compare
without any registration.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import requests
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.ops import transform as map_shape
from shapely.ops import unary_union

TILE_TRANSFORMS = ("GridTransform_double_2_2", "MeshTransform_double_2_2")
#: Seconds to wait for the volume's VikingXML, and for one mosaic file. Provisional: no measured download times;
#: mosaics are the larger transfer.
XML_TIMEOUT_SECONDS, MOSAIC_TIMEOUT_SECONDS = 120, 300
PAIRS = re.compile(r"(-?[\d.eE+-]+)\s+(-?[\d.eE+-]+)")


def _attr(e: ET.Element, name: str) -> str | None:  # older VikingXML files spell attributes in lower case
    return e.get(name) or e.get(name[0].lower() + name[1:])


def mosaic_urls(volume_xml: str) -> dict[int, str]:
    """Section number -> the mosaic Viking shows it with, read from the volume's VikingXML."""
    root = ET.fromstring(requests.get(volume_xml, timeout=XML_TIMEOUT_SECONDS).content)
    base = (_attr(root, "Path") or volume_xml.rsplit("/", 1)[0]).rstrip("/")
    urls: dict[int, str] = {}
    for s in root.iter():
        if s.tag.lower() != "section":
            continue
        z = int(_attr(s, "Number"))
        for t in s:
            if t.tag.lower() == "transform" and (z not in urls or (_attr(t, "UseForVolume") or "").lower() == "true"):
                urls[z] = f"{base}/{_attr(s, 'Path')}/{_attr(t, 'Path')}"
    return urls


def imaged_area(url: str, cache: Path = Path("mosaics")):
    """The union of the tiles' outlines in one mosaic file, in mosaic pixels."""
    file = cache / url.split("/", 3)[3].replace("/", "_")
    if not file.exists():
        cache.mkdir(exist_ok=True)
        r = requests.get(url, timeout=MOSAIC_TIMEOUT_SECONDS)
        r.raise_for_status()
        file.write_bytes(r.content)
    tiles = []
    for line in file.read_text().splitlines():
        kind, _, rest = line.partition(" ")
        if kind not in TILE_TRANSFORMS:
            continue
        vp = [float(v) for v in rest.split(" fp ")[0].split()[2:]]
        # Grid: the mosaic X, Y of each grid point. Mesh: tile X, Y (0 to 1), then mosaic X, Y, for each point
        xy = list(zip(vp[0::2], vp[1::2])) if kind.startswith("Grid") else list(zip(vp[2::4], vp[3::4]))
        tiles.append(MultiPoint(xy).convex_hull)
    if not tiles:
        raise ValueError(f"{url}: no grid or mesh tile transforms; this script reads only those")
    return unary_union(tiles)


def outline_and_holes(area, min_hole_px2: float = 0.0):
    """The imaged area with its holes filled, and the holes (gaps of missing tiles) larger than min_hole_px2."""
    parts = getattr(area, "geoms", [area])
    outline = unary_union([Polygon(p.exterior) for p in parts])
    holes = [h for p in parts for h in (Polygon(i) for i in p.interiors) if h.area > min_hole_px2]
    return outline, holes


def location_shape(location: dict, wkt: str | None = None):
    """A location as a shape in its section's mosaic space.

    Points (Radius 0) become a point, circles a polygon of the circle. Outlines and lines need their MosaicShape
    well-known text (``wkt``): an outline becomes its outer ring, a line its control points."""
    code, r = location["TypeCode"], location["Radius"] or 0
    if code in (0, 1) or not wkt:
        p = Point(location["X"], location["Y"])
        return p.buffer(r, quad_segs=8) if code == 1 and r > 0 else p
    first_ring = re.search(r"\(\s*([^()]+)\)", wkt).group(1)
    xy = [(float(x), float(y)) for x, y in PAIRS.findall(first_ring)]
    if code in (4, 6) and len(xy) >= 3:
        return Polygon(xy).buffer(0)  # buffer(0) repairs a self-crossing outline
    return LineString(xy) if len(xy) > 1 else Point(xy[0])


def to_volume(transform, shape):
    """A mosaic-space shape mapped into volume space, vertex by vertex, through transform.forward(points)."""

    def forward(x, y, z=None):
        out, _ = transform.forward(np.column_stack([np.atleast_1d(x), np.atleast_1d(y)]).astype(float))
        return out[:, 0], out[:, 1]

    return map_shape(forward, shape)
