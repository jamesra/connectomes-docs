"""Preview what a volume-position refresh will change: run an analysis on the positions a refresh would write.

Viking stores each location in its section's mosaic pixels (``X``, ``Y``, ``MosaicShape``) and keeps a copy in
volume space (``VolumeX``, ``VolumeY``, ``VolumeShape``), written through the volume's default slice-to-volume
registration when the location was last saved or refreshed. **Update Volume Positions** rewrites the copy through the
current registration. This module does the same mapping in memory, on the rows an analysis reads from OData, so the
analysis can be run twice: once on the stored positions and once on the positions the refresh will write. It writes
nothing to the volume.

The mapping is the one ``volume_frame_check.py`` uses. Points and circles (``TypeCode`` 0 and 1): ``X``, ``Y``
mapped through the default group's ``.stos`` for the section. Every other shape (lines, curves, polygons): the first
vertex of ``MosaicShape`` is mapped and the whole stored shape, with its ``VolumeX``, ``VolumeY``, is moved by the
same amount. A section the group has no transform for (the reference section, a damaged one), and a point outside
the ``.stos`` grid, keep their stored position.

Usage::

    import motifs
    from preview_refresh import CurrentPositions

    current = CurrentPositions()                         # RC1; CurrentPositions(vikingxml=...) for another volume
    chains, synapses = motifs.find_motif("RodBC", "yAC Ai", "RodBC", fetch=current.get_all)
    print(current.summary())

For a script whose functions take no ``fetch`` argument, ``current.patch(module, ...)`` replaces ``get_all`` in each
module named (every module that imported it), and ``current.unpatch()`` puts the originals back.

Only queries that return locations are mapped (``Locations``, ``Locations(<id>)``, ``Structures(<id>)/Locations``),
not locations expanded inside another query. Needs ``requests`` and ``numpy``, and ``compare_cell_class.py`` and ``volume_frame_check.py`` in the same
folder. Python 3.10 or later.
"""

from __future__ import annotations

import re
import threading
import xml.etree.ElementTree as ET
from types import ModuleType
from typing import Any, Callable

import numpy as np
import requests

import compare_cell_class
from volume_frame_check import FIRST_VERTEX, Group

VIKINGXML = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
#: Fields the mapping needs; added to a query's ``$select`` and removed from its rows again.
NEEDED = ("Z", "X", "Y", "TypeCode", "MosaicShape", "VolumeShape", "VolumeX", "VolumeY")
#: Queries whose rows are locations: ``Locations``, ``Locations(<id>)``, ``Structures(<id>)/Locations``.
LOCATIONS = re.compile(r"(^|/)Locations(\(\d+\))?$")
NUMBER_PAIR = re.compile(r"(-?[0-9.]+(?:[eE][+-]?[0-9]+)?)\s+(-?[0-9.]+(?:[eE][+-]?[0-9]+)?)")


def _wkt(shape: Any) -> str:
    return (shape or {}).get("Geometry", {}).get("WellKnownText") or ""


def _moved_wkt(text: str, dx: float, dy: float) -> str:
    """The WKT with every x y pair moved by (dx, dy)."""
    return NUMBER_PAIR.sub(lambda m: f"{float(m.group(1)) + dx:.6f} {float(m.group(2)) + dy:.6f}", text)


class CurrentPositions:
    """Maps OData location rows to the volume positions the volume's current default registration gives them."""

    def __init__(self, vikingxml: str = VIKINGXML, fetch: Callable[..., list] | None = None):
        self.fetch = fetch or compare_cell_class.get_all
        session = requests.Session()
        root = ET.fromstring(session.get(vikingxml, timeout=120).content)
        base = (root.get("path") or vikingxml.rsplit("/", 1)[0]).rstrip("/")
        groups = [Group(session, base, g) for g in root.iter("StosGroup")]
        if not groups:
            raise ValueError(f"no StosGroup in {vikingxml}")
        default = root.get("DefaultStosGroup")
        self.group = next((g for g in groups if g.name == default), groups[0])
        self._lock = threading.Lock()
        self._patched: list[tuple[ModuleType, Callable]] = []
        #: Location ID -> (section, distance in pixels between the stored and the mapped position).
        self.moved: dict[int, tuple[int, float]] = {}
        #: Location IDs kept at their stored position (no transform for the section, or outside the grid).
        self.unmapped: set[int] = set()

    def _transform(self, z: int):
        with self._lock:  # the group fetches each .stos once; analyses call from several threads
            return self.group.transform(int(z))

    def remap(self, row: dict) -> None:
        """Move one location row's volume fields to where the current registration puts them."""
        t = self._transform(row["Z"])
        if t is None:
            self.unmapped.add(row["ID"])
            return
        if row.get("TypeCode") in (0, 1):
            mosaic = np.array([[row["X"], row["Y"]]], dtype=float)
            stored = np.array([row["VolumeX"], row["VolumeY"]], dtype=float)
        else:
            m, v = FIRST_VERTEX.search(_wkt(row.get("MosaicShape"))), FIRST_VERTEX.search(_wkt(row.get("VolumeShape")))
            if not (m and v):
                self.unmapped.add(row["ID"])
                return
            mosaic = np.array([list(map(float, m.groups()))])
            stored = np.array(list(map(float, v.groups())))
        fresh, inside = t.forward(mosaic)
        if not inside[0]:
            self.unmapped.add(row["ID"])
            return
        dx, dy = fresh[0] - stored
        row["VolumeX"], row["VolumeY"] = row["VolumeX"] + dx, row["VolumeY"] + dy
        text = _wkt(row.get("VolumeShape"))
        if text:
            row["VolumeShape"]["Geometry"]["WellKnownText"] = _moved_wkt(text, dx, dy)
        self.moved[row["ID"]] = (int(row["Z"]), float(np.hypot(dx, dy)))

    def get_all(self, path: str, params: dict[str, str] | None = None) -> list[dict[str, Any]]:
        """``compare_cell_class.get_all``, with every location row mapped through the current registration."""
        if not LOCATIONS.search(path.split("?")[0]):
            return self.fetch(path, params)
        params = dict(params or {})
        selected = [f.strip() for f in params.get("$select", "").split(",") if f.strip()]
        if "$apply" in params or (selected and not {"VolumeX", "VolumeY", "VolumeShape"} & set(selected)):
            return self.fetch(path, params)  # reads no volume position
        added = [f for f in ("ID",) + NEEDED if selected and f not in selected]
        if selected:
            params["$select"] = ",".join(selected + added)
        rows = self.fetch(path, params)
        for row in rows:
            self.remap(row)
            for f in added:
                row.pop(f, None)
        return rows

    def patch(self, *modules: ModuleType) -> None:
        """Make each module's ``get_all`` read mapped positions (until ``unpatch``)."""
        for module in modules:
            self._patched.append((module, module.get_all))
            module.get_all = self.get_all

    def unpatch(self) -> None:
        """Give every patched module its own ``get_all`` back."""
        while self._patched:
            module, original = self._patched.pop()
            module.get_all = original

    def summary(self, nm_per_px: float | None = None) -> str:
        """How far the mapped positions lie from the stored ones, in µm (pixels times the volume's ``Scale()``)."""
        if nm_per_px is None:
            nm_per_px = self.fetch("Scale()")[0]["X"]["Value"]
        if not self.moved:
            return f"no locations mapped; {len(self.unmapped)} kept at their stored position"
        um = np.array([d for _, d in self.moved.values()]) * nm_per_px / 1000
        return (f"{len(um)} locations mapped through {self.group.name}: stored positions a median "
                f"{np.median(um):.2f} um from the mapped ones, {np.quantile(um, 0.9):.2f} um at the 90th percentile, "
                f"largest {um.max():.2f} um; {(um > 3).mean():.0%} more than 3 um; "
                f"{len(self.unmapped)} kept at their stored position")

    def by_section(self, nm_per_px: float | None = None) -> dict[int, float]:
        """Median distance (µm) between stored and mapped positions, per section, for the locations read so far."""
        if nm_per_px is None:
            nm_per_px = self.fetch("Scale()")[0]["X"]["Value"]
        per: dict[int, list[float]] = {}
        for z, d in self.moved.values():
            per.setdefault(z, []).append(d * nm_per_px / 1000)
        return {z: float(np.median(v)) for z, v in sorted(per.items())}
