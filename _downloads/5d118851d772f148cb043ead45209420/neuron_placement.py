"""Put annotated contacts on a NEURON model of a cell: the section and position of each, and gap junctions between cells.

NEURON's ``Import3d`` makes one section of each unbranched run of rows of an SWC file and names them ``dend_0[0]``,
``dend_0[1]``, ... in row order; the soma row becomes ``soma[0]``. ``section_map`` builds the same sections from the
rows, so contacts can be placed on them on any system, without NEURON. ``place`` puts each contact centre on the
nearest point of the cable (or on the soma when the soma's surface is nearer) and gives its section and ``x``.
``couple`` joins two segments with a gap-junction conductance in NEURON.

The rows are those of ``cell_skeleton.soma_merged``: micrometres, the soma merged into row 1, rows depth first.

Usage, in Python::

    from neuron_placement import place
    spots = place(sim, centres)  # centres: (k, 3) array in µm

Needs ``numpy`` and ``pandas``. ``place`` also needs ``synapse_density.py`` and what it needs (``cell_skeleton.py``,
``compare_cell_class.py``, ``requests``) in the same folder; ``couple`` and ``at`` need NEURON. Python 3.10 or later.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class SectionMap:
    """The sections NEURON's Import3d makes from simulator rows."""

    xyz: dict[int, np.ndarray]  # row number: position, µm
    radius: dict[int, float]  # row number: radius, µm
    parent: dict[int, int]  # row number: parent row (-1 for the root)
    section: dict[int, int]  # row number: index i of its section dend_0[i] (every row but the root)
    points: list[list[int]]  # each section's rows, with the branch point it starts from (not the soma)
    arc: dict[tuple[int, int], float]  # (section, row): distance from the section's start, µm
    length: list[float]  # each section's length, µm


# [sections]
def section_map(sim: list[tuple]) -> SectionMap:
    """NEURON's sections of the rows, in Import3d's order.

    A section starts at a child of the soma or of a branch point. Its 3D points are its rows plus the branch point it
    starts from; a section on the soma starts at its own first row (the soma is a sphere).
    """
    xyz = {n: np.array([x, y, z]) for n, _, x, y, z, _, _ in sim}
    radius = {n: r for n, *_, r, _ in sim}
    parent = {n: p for n, *_, p in sim}
    children = pd.Series(list(parent.values())).value_counts()
    section, points = {}, []
    for n, *_, p in sim[1:]:
        if p == 1 or children[p] > 1:
            points.append([n] if p == 1 else [p, n])
        else:
            points[section[p]].append(n)
        section[n] = len(points) - 1
    arc, length = {}, []
    for s, run in enumerate(points):
        steps = [0.0] + [float(np.linalg.norm(xyz[b] - xyz[a])) for a, b in zip(run, run[1:])]
        arc.update({(s, n): d for n, d in zip(run, np.cumsum(steps))})
        length.append(sum(steps))
    return SectionMap(xyz, radius, parent, section, points, arc, length)
# [/sections]


# [place]
def place(sim: list[tuple] | SectionMap, centre: np.ndarray) -> pd.DataFrame:
    """NEURON section, x, distance outside the cable (µm) and section length for each contact centre (µm).

    A contact goes on the nearest point of the cable (nearest to the process surface), or on the soma if the soma's
    surface is nearer. ``Gap_um`` is the distance from that point minus the process radius there: about 0 for a
    contact on the membrane, below 0 inside the drawn radius. ``x`` runs from 0 at the section's start to 1 at its end.
    """
    from synapse_density import surface_nearest

    m = sim if isinstance(sim, SectionMap) else section_map(sim)
    child = np.array([n for n in m.parent if n != 1])  # one stretch of cable from each row to its parent
    a = np.array([m.xyz[m.parent[n]] for n in child])
    b = np.array([m.xyz[n] for n in child])
    nearest, t, gap = surface_nearest(centre, a, b, np.array([m.radius[m.parent[n]] for n in child]),
                                      np.array([m.radius[n] for n in child]))
    soma_gap = np.linalg.norm(centre - m.xyz[1], axis=1) - m.radius[1]
    placed = []
    for i, j in enumerate(nearest):
        n, p = child[j], m.parent[child[j]]
        s = m.section[n]
        if soma_gap[i] <= gap[i]:
            placed.append(("soma[0]", 0.5, soma_gap[i], np.nan))
        else:
            start = m.arc.get((s, p), 0.0)  # a stretch from the soma starts at its section's first point
            placed.append((f"dend_0[{s}]", (start + t[i] * (m.arc[(s, n)] - start)) / m.length[s], gap[i],
                           m.length[s]))
    return pd.DataFrame(placed, columns=["Section", "X", "Gap_um", "SectionL_um"])
# [/place]


# [couple]
def at(section, x: float):
    """The segment of a NEURON section at x, moved just inside the section: x 0 or 1 is a section end, of no area."""
    return section(min(max(x, 1e-6), 1 - 1e-6))


def couple(seg_pairs, g_ns: float) -> list:
    """A conductance of g_ns nS between the two segments of each pair, one LinearMechanism per pair.

    Rows for membrane potentials are current densities (mA/cm2): each row's conductance is divided by its own
    segment's area, g_ns * 1e-9 S / (area um2 * 1e-8 cm2/um2). Keep the list returned: a mechanism exists only while
    it is referenced.
    """
    from neuron import h

    kept = []
    for one, two in seg_pairs:
        g, c = h.Matrix(2, 2, 2), h.Matrix(2, 2, 2)  # sparse; c stays 0
        for row, seg in enumerate((one, two)):
            g.setval(row, row, 0.1 * g_ns / seg.area())
            g.setval(row, 1 - row, -0.1 * g_ns / seg.area())
        nodes = h.SectionList()
        nodes.append(sec=one.sec)
        nodes.append(sec=two.sec)
        y, b, x = h.Vector(2), h.Vector(2), h.Vector([one.x, two.x])
        kept.append((h.LinearMechanism(c, g, y, b, nodes, x), g, c, y, b, nodes, x))
    return kept
# [/couple]
