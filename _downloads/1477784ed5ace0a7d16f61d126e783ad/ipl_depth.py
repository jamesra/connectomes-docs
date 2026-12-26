"""Place annotations by depth in the inner plexiform layer (IPL) of RC1, from the volume's boundary markers.

Annotators marked where the inner nuclear layer (INL) meets the IPL, and where the IPL meets the ganglion cell layer
(GCL), with two structure types: ``INL-IPL Boundary`` and ``IPL-GCL Boundary``. Each marker is a circle on one
section. This script fits a smooth surface through each set of markers and gives every annotation its IPL depth:
0 on the INL/IPL surface, 1 on the IPL/GCL surface, below 0 in the INL and above 1 in the GCL.

Depth is measured along the section axis (Z) at the annotation's own X and Y, the way most stratification studies do.
Positions are in volume space (``VolumeX``, ``VolumeY``), the only coordinates comparable across sections.

Usage::

    python ipl_depth.py --cell 180 --cell 5544 --out .

prints how well the surfaces fit, then each cell's median depth, and writes ``rc1_ipl_depth.csv`` (one row per
annotation). Needs ``requests``, ``numpy`` and ``pandas`` (``pip install requests numpy pandas``) and
``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, get_all
from corrected_positions import corrected_xy_px

#: The two boundary structure types, by their RC1 names.
BOUNDARIES = {"INL": "INL-IPL Boundary", "GCL": "IPL-GCL Boundary"}
#: Markers further than this many robust standard deviations from the surface fitted without them are left out and
#: reported. On RC1 this leaves out only markers far off the others (outside the volume, or on the wrong layer).
OUTLIER_SD = 5.0
#: Points per block when the surface is evaluated, so the point-by-marker distance matrix stays small in memory
#: (5000 x a few hundred markers). Provisional: not tuned.
POINTS_PER_BLOCK = 5000
#: Most refits of the surface while the set of markers used keeps changing. Provisional: the loop normally ends when
#: the set stops changing, well before this.
MAX_REFITS = 20
#: Standard deviation of a normal distribution = 1.4826 x its median absolute deviation (1 / the 75th percentile of a
#: standard normal; Rousseeuw and Croux 1993).
MAD_TO_SD = 1.4826
#: Width (µm) of the Gaussian that bends the trend toward nearby markers. On RC1, leave-one-out errors for 5, 10, 20
#: and 40 µm were smallest at 10 µm for the INL markers and close to it for the GCL markers.
SMOOTH_UM = 10.0


def volume_scale() -> tuple[float, float, float]:
    """Nanometres per volume pixel in X and Y, and per section in Z, from the service."""
    scale = get_all("Scale()")[0]
    return scale["X"]["Value"], scale["Y"]["Value"], scale["Z"]["Value"]


def to_um(rows: pd.DataFrame, scale: tuple[float, float, float]) -> np.ndarray:
    """``VolumeX``, ``VolumeY`` and ``Z`` of each row as (x, y, z) in µm."""
    sx, sy, sz = scale
    return np.column_stack([rows["VolumeX"] * sx, rows["VolumeY"] * sy, rows["Z"] * sz]) / 1000.0


def _trend_terms(xy: np.ndarray) -> np.ndarray:
    """A quadratic in x and y (scaled to about 1 across the volume, to keep the fit well conditioned)."""
    x, y = xy[:, 0] / 100.0, xy[:, 1] / 100.0
    return np.column_stack([np.ones_like(x), x, y, x * x, x * y, y * y])


@dataclass
class BoundarySurface:
    """One boundary: z (µm) as a smooth function of x and y (µm), fitted to the markers."""

    name: str
    markers: pd.DataFrame  # every marker location: ID, ParentID, Z, VolumeX, VolumeY, and the fit's Residual, Used
    xyz: np.ndarray  # the markers used, in µm
    coefficients: np.ndarray = field(repr=False)
    residuals: np.ndarray = field(repr=False)

    def _bend(self, xy: np.ndarray, skip_self: bool = False) -> np.ndarray:
        """Gaussian-weighted mean of nearby markers' residuals, shrunk toward 0 where markers are few."""
        d2 = ((xy[:, None, :] - self.xyz[None, :, :2]) ** 2).sum(axis=2)
        weight = np.exp(-d2 / (2 * SMOOTH_UM**2))
        if skip_self:
            np.fill_diagonal(weight, 0.0)
        return (weight @ self.residuals) / (weight.sum(axis=1) + 1.0)

    def height(self, xy: np.ndarray) -> np.ndarray:
        """The surface's z (µm) at each (x, y) in µm."""
        out = np.empty(len(xy))
        for start in range(0, len(xy), POINTS_PER_BLOCK):  # keeps the distance matrix small
            part = xy[start:start + POINTS_PER_BLOCK]
            out[start:start + POINTS_PER_BLOCK] = _trend_terms(part) @ self.coefficients + self._bend(part)
        return out

    def leave_one_out_um(self) -> float:
        """Root-mean-square error (µm) of predicting each used marker's z from the others."""
        predicted = _trend_terms(self.xyz[:, :2]) @ self.coefficients + self._bend(self.xyz[:, :2], skip_self=True)
        return float(np.sqrt(np.mean((self.xyz[:, 2] - predicted) ** 2)))

    def nearest_marker_um(self, xy: np.ndarray) -> np.ndarray:
        """Distance (µm) in x and y from each point to the nearest marker used."""
        out = np.empty(len(xy))
        for start in range(0, len(xy), POINTS_PER_BLOCK):
            part = xy[start:start + POINTS_PER_BLOCK]
            d2 = ((part[:, None, :] - self.xyz[None, :, :2]) ** 2).sum(axis=2)
            out[start:start + POINTS_PER_BLOCK] = np.sqrt(d2.min(axis=1))
        return out


# [fit]
def fit_boundary(name: str, scale: tuple[float, float, float]) -> BoundarySurface:
    """Fetch every marker of one boundary type and fit its surface, leaving out markers far from the trend."""
    types = {row["Name"].strip(): row["ID"] for row in get_all("StructureTypes", {"$select": "ID,Name"})}
    rows = pd.DataFrame(get_all("Locations", {"$filter": f"Parent/TypeID eq {types[BOUNDARIES[name]]}",
                                              "$select": "ID,ParentID,Z,VolumeX,VolumeY"}))
    xyz = to_um(rows, scale)
    used = np.ones(len(rows), dtype=bool)
    for _ in range(MAX_REFITS):  # refit until the set of markers used stops changing
        coefficients, *_ = np.linalg.lstsq(_trend_terms(xyz[used, :2]), xyz[used, 2], rcond=None)
        surface = BoundarySurface(name, rows, xyz[used], coefficients,
                                  xyz[used, 2] - _trend_terms(xyz[used, :2]) @ coefficients)
        # Each marker against the surface fitted without it, so a lone stray marker cannot pull the surface onto
        # itself, while a group of markers that agree with each other (a real bend) is kept.
        residual = np.empty(len(rows))
        residual[used] = xyz[used, 2] - (_trend_terms(xyz[used, :2]) @ coefficients
                                         + surface._bend(xyz[used, :2], skip_self=True))
        residual[~used] = xyz[~used, 2] - surface.height(xyz[~used, :2])
        spread = MAD_TO_SD * np.median(np.abs(residual[used]))  # a standard deviation that ignores outliers
        now_used = np.abs(residual) <= OUTLIER_SD * spread
        if (now_used == used).all():
            break
        used = now_used
    rows["Residual_um"] = residual.round(2)
    rows["Used"] = used
    return surface
# [/fit]


@dataclass
class IPL:
    """Both boundary surfaces, and the depth of any point between them."""

    inl: BoundarySurface
    gcl: BoundarySurface
    scale: tuple[float, float, float]

    # [depth]
    def depth(self, rows: pd.DataFrame) -> pd.DataFrame:
        """``rows`` (with ``VolumeX``, ``VolumeY``, ``Z``) plus IPL depth columns.

        ``IPLDepth`` is 0 at the INL/IPL surface and 1 at the IPL/GCL surface, measured along Z at the row's own X
        and Y. ``Depth_um`` is the distance from the INL/IPL surface along Z and ``IPLThickness_um`` the IPL's
        thickness along Z there. ``NearestMarker_um`` is how far the row is from the nearest marker of either
        boundary: the surfaces are guesses where it is large.
        """
        xyz = to_um(rows, self.scale)
        z_inl, z_gcl = self.inl.height(xyz[:, :2]), self.gcl.height(xyz[:, :2])
        out = rows.copy()
        out["Depth_um"] = (xyz[:, 2] - z_inl) * np.sign(z_gcl - z_inl)
        out["IPLThickness_um"] = np.abs(z_gcl - z_inl)
        out["IPLDepth"] = (xyz[:, 2] - z_inl) / (z_gcl - z_inl)
        out["NearestMarker_um"] = np.maximum(self.inl.nearest_marker_um(xyz[:, :2]),
                                             self.gcl.nearest_marker_um(xyz[:, :2]))
        return out.round({"Depth_um": 2, "IPLThickness_um": 2, "IPLDepth": 3, "NearestMarker_um": 1})
    # [/depth]

    def summary(self) -> pd.DataFrame:
        """Per boundary: markers used and left out, the leave-one-out error, and that error as a share of the IPL."""
        both = np.vstack([self.inl.xyz[:, :2], self.gcl.xyz[:, :2]])
        thickness = np.median(np.abs(self.gcl.height(both) - self.inl.height(both)))
        table = pd.DataFrame([{
            "Boundary": BOUNDARIES[surface.name],
            "Markers used": int(surface.markers["Used"].sum()),
            "Left out": int((~surface.markers["Used"]).sum()),
            "Leave-one-out error (um)": round(surface.leave_one_out_um(), 2),
            "Error / IPL thickness": round(surface.leave_one_out_um() / thickness, 3),
        } for surface in (self.inl, self.gcl)]).set_index("Boundary")
        table.attrs["IPL thickness along Z (um, median at the markers)"] = round(float(thickness), 2)
        return table

    def left_out(self) -> pd.DataFrame:
        """The markers the fits left out, with how far (µm, along Z) each lies from its surface's trend."""
        parts = [surface.markers[~surface.markers["Used"]].assign(Boundary=BOUNDARIES[surface.name])
                 for surface in (self.inl, self.gcl)]
        return pd.concat(parts)[["Boundary", "ParentID", "ID", "Z", "Residual_um"]]


def load_ipl() -> IPL:
    """Fit both RC1 boundary surfaces (a few seconds; the markers are a few hundred locations)."""
    scale = volume_scale()
    return IPL(fit_boundary("INL", scale), fit_boundary("GCL", scale), scale)


# [cells]
def cell_depths(ipl: IPL, cell_ids: list[int], child_type: str | None = None) -> pd.DataFrame:
    """IPL depth of every location of the cells, or of their child structures of one type (e.g. Ribbon Synapse).

    One row per location, with the cell's ID in ``Cell``. A child structure drawn on several sections has a row per
    section.
    """
    columns = "ID,ParentID,Z,VolumeX,VolumeY"
    if child_type is None:
        owners = {cell: cell for cell in cell_ids}
    else:
        types = {row["Name"].strip(): row["ID"] for row in get_all("StructureTypes", {"$select": "ID,Name"})}
        owners = {}
        for chunk in chunks(cell_ids):
            for child in get_all("Structures", {"$filter": f"ParentID in ({chunk}) and TypeID eq {types[child_type]}",
                                                "$select": "ID,ParentID"}):
                owners[child["ID"]] = child["ParentID"]
    rows = []
    for chunk in chunks(owners):
        rows += get_all("Locations", {"$filter": f"ParentID in ({chunk})", "$select": columns})
    rows = pd.DataFrame(rows, columns=columns.split(","))
    rows.insert(0, "Cell", rows["ParentID"].map(owners))
    rows, _stamp = corrected_xy_px(rows, list(owners), ipl.scale[0])  # measurements use corrected positions
    return ipl.depth(rows)
# [/cells]


def per_cell(depths: pd.DataFrame) -> pd.DataFrame:
    """Median IPL depth and the 10th to 90th percentile range per cell, with the number of rows behind each."""
    grouped = depths.groupby("Cell")["IPLDepth"]
    return pd.DataFrame({"Rows": grouped.size(), "Median": grouped.median().round(2),
                         "P10": grouped.quantile(0.1).round(2), "P90": grouped.quantile(0.9).round(2)})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cell", type=int, action="append", required=True, help="cell ID; repeat for more cells")
    parser.add_argument("--child-type", default=None,
                        help="measure this child structure type instead of the cell itself, e.g. 'Ribbon Synapse'")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    ipl = load_ipl()
    summary = ipl.summary()
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(summary)
        for key, value in summary.attrs.items():
            print(f"{key}: {value}")
        print("\nMarkers left out of the fits:")
        print(ipl.left_out().to_string(index=False))
        depths = cell_depths(ipl, args.cell, args.child_type)
        print("\nIPL depth per cell (0 = INL/IPL border, 1 = IPL/GCL border):")
        print(per_cell(depths))
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / "rc1_ipl_depth.csv"
    depths.to_csv(path, index=False)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
