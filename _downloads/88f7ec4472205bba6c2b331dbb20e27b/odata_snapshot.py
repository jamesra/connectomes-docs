"""Save the RC1 OData rows an analysis uses, with the query time and software versions, so it can be rerun and compared.

Annotations change every day, and the OData service has no version number or dated view: the rows you downloaded
are the only exact record of what an analysis saw. A snapshot is a folder holding those rows (one gzip-compressed
JSON file per query, exactly as the service returned them) and ``manifest.json``: the service address, the time of
every query (UTC), the number of rows and a SHA-256 of each file, the Python and package versions, and a SHA-256 of
every script in this folder that the run imported.

Usage::

    python odata_snapshot.py save --out snapshot-a
    python odata_snapshot.py matrix --snapshot snapshot-a --out .
    python odata_snapshot.py compare snapshot-a snapshot-b --out .

``save`` downloads the rows ``connectivity_matrix.py`` needs. ``matrix`` rebuilds the class matrices from a snapshot
without the network and writes ``rc1_class_edges.csv``, an edge list for NetworkX or R. ``compare`` lists what changed
between two snapshots: cells added, removed or relabelled, links added or removed, and the change in every square of
the matrix. Any script can record into a snapshot by passing ``Snapshot(folder, record=True).get_all`` as its
``fetch``. Needs ``requests`` and ``pandas`` and ``compare_cell_class.py``, ``partner_classes.py`` and
``connectivity_matrix.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import platform
import re
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

import pandas as pd

from compare_cell_class import ODATA, get_all

PACKAGES = ("requests", "pandas", "numpy", "matplotlib")
HERE = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# [snapshot]
class Snapshot:
    """A folder of saved OData query results. ``get_all`` has the signature of ``compare_cell_class.get_all``.

    With ``record=True`` (a new folder) each query goes to the live service and its rows are saved; without it, each
    query is answered from the saved rows, and a query that was never saved raises ``KeyError``, so an offline rerun
    provably uses nothing but the snapshot.
    """

    def __init__(self, folder: Path | str, record: bool = False):
        self.folder, self.record = Path(folder), record
        manifest = self.folder / "manifest.json"
        if record:
            if manifest.exists():
                raise FileExistsError(f"{manifest} exists; record each snapshot into a new folder")
            self.folder.mkdir(parents=True, exist_ok=True)
            self.manifest: dict[str, Any] = {"service": ODATA, "created_utc": now(), "requests": []}
        else:
            self.manifest = json.loads(manifest.read_text(encoding="utf-8"))

    @staticmethod
    def key(path: str, params: dict[str, str] | None) -> str:
        return json.dumps([path, sorted((params or {}).items())])

    def get_all(self, path: str, params: dict[str, str] | None = None) -> list[dict[str, Any]]:
        key = self.key(path, params)
        for entry in self.manifest["requests"]:
            if entry["key"] == key:
                with gzip.open(self.folder / entry["file"], "rt", encoding="utf-8") as f:
                    return json.load(f)
        if not self.record:
            raise KeyError(f"query not in snapshot {self.folder}: {path} {params or ''}")
        rows = get_all(path, params)
        name = f"{len(self.manifest['requests']):03d}_{re.sub(r'[^A-Za-z0-9]+', '_', path).strip('_')}.json.gz"
        with gzip.open(self.folder / name, "wt", encoding="utf-8") as f:
            json.dump(rows, f)
        self.manifest["requests"].append({"key": key, "path": path, "params": params or {}, "queried_utc": now(),
                                          "rows": len(rows), "file": name, "sha256": sha256(self.folder / name)})
        self.save_manifest()
        return rows

    def save_manifest(self) -> None:
        """Write manifest.json with the software versions of this run."""
        self.manifest["software"] = software()
        (self.folder / "manifest.json").write_text(json.dumps(self.manifest, indent=2) + "\n", encoding="utf-8")
# [/snapshot]


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def software() -> dict[str, Any]:
    """Python and package versions, and the SHA-256 of every script from this folder that is loaded."""
    packages = {}
    for name in PACKAGES:
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            pass
    scripts = {Path(module.__file__).name: sha256(Path(module.__file__))
               for module in list(sys.modules.values())
               if getattr(module, "__file__", None) and Path(module.__file__).resolve().parent == HERE}
    return {"python": platform.python_version(), "packages": packages, "scripts": dict(sorted(scripts.items()))}


# [edges]
def class_edges(links: pd.DataFrame) -> pd.DataFrame:
    """One row per class pair and kind: links, and distinct cell pairs behind them. Gap junctions are listed once
    per unordered pair (``Pre`` and ``Post`` in alphabetical order)."""
    links = links.copy()
    gap = links["Kind"] == "gap junction"
    swap = gap & (links["PreClass"] > links["PostClass"])
    links.loc[swap, ["PreClass", "PostClass", "PreCell", "PostCell"]] = \
        links.loc[swap, ["PostClass", "PreClass", "PostCell", "PreCell"]].to_numpy()
    grouped = links.groupby(["PreClass", "PostClass", "Kind"])
    edges = pd.DataFrame({"Links": grouped.size(),
                          "CellPairs": grouped.apply(lambda g: len(g[["PreCell", "PostCell"]].drop_duplicates()),
                                                     include_groups=False)})
    return edges.reset_index().sort_values(["Kind", "Links"], ascending=[True, False])
# [/edges]


def build(snapshot: Snapshot, min_cells: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The matrix links and coverage of a snapshot, as ``connectivity_matrix.py`` computes them."""
    from connectivity_matrix import coverage, matrix_links

    links, children = matrix_links(min_cells, fetch=snapshot.get_all)
    return links, coverage(children)


# [compare]
def compare(old: Snapshot, new: Snapshot, min_cells: int) -> dict[str, pd.DataFrame]:
    """What changed between two snapshots: cells, links, and every square of the class matrices."""
    query = ("Structures", {"$select": "ID,ParentID,TypeID,Label"})
    s_old = pd.DataFrame(old.get_all(*query)).set_index("ID")
    s_new = pd.DataFrame(new.get_all(*query)).set_index("ID")
    cells_old, cells_new = s_old[s_old["TypeID"] == 1], s_new[s_new["TypeID"] == 1]
    both = cells_old.index.intersection(cells_new.index)
    label_old = cells_old.loc[both, "Label"].fillna("").str.strip()
    label_new = cells_new.loc[both, "Label"].fillna("").str.strip()
    relabelled = pd.DataFrame({"Old": label_old, "New": label_new})[label_old != label_new]

    link_query = ("StructureLinks", {"$select": "SourceID,TargetID"})
    l_old = {(r["SourceID"], r["TargetID"]) for r in old.get_all(*link_query)}
    l_new = {(r["SourceID"], r["TargetID"]) for r in new.get_all(*link_query)}

    e_old = class_edges(build(old, min_cells)[0]).set_index(["PreClass", "PostClass", "Kind"])["Links"]
    e_new = class_edges(build(new, min_cells)[0]).set_index(["PreClass", "PostClass", "Kind"])["Links"]
    squares = pd.DataFrame({"Old": e_old, "New": e_new}).fillna(0).astype(int)
    squares["Change"] = squares["New"] - squares["Old"]
    squares = squares[squares["Change"] != 0].sort_values("Change", key=abs, ascending=False)

    counts = pd.DataFrame({"Old": [old.manifest["created_utc"], len(s_old), len(cells_old), len(l_old)],
                           "New": [new.manifest["created_utc"], len(s_new), len(cells_new), len(l_new)]},
                          index=["Snapshot taken (UTC)", "Structures", "Cells", "Structure links"])
    changes = pd.Series({"Cells added": len(cells_new.index.difference(cells_old.index)),
                         "Cells removed": len(cells_old.index.difference(cells_new.index)),
                         "Cells relabelled": len(relabelled),
                         "Links added": len(l_new - l_old), "Links removed": len(l_old - l_new),
                         "Matrix squares changed": len(squares)}, name="Count").to_frame()
    return {"counts": counts, "changes": changes, "relabelled": relabelled, "squares": squares.reset_index()}
# [/compare]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    save = commands.add_parser("save", help="download the matrix's rows into a new snapshot folder")
    save.add_argument("--out", type=Path, required=True, help="new folder for the snapshot")
    matrix = commands.add_parser("matrix", help="rebuild the class matrices from a snapshot, offline")
    matrix.add_argument("--snapshot", type=Path, required=True, help="snapshot folder")
    matrix.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    diff = commands.add_parser("compare", help="what changed between two snapshots")
    diff.add_argument("old", type=Path, help="the earlier snapshot folder")
    diff.add_argument("new", type=Path, help="the later snapshot folder")
    diff.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    for sub in (save, matrix, diff):
        sub.add_argument("--min-cells", type=int, default=15,
                         help="a label needs this many cells to get its own row (default 15)")
    args = parser.parse_args()

    if args.command == "save":
        snapshot = Snapshot(args.out, record=True)
        snapshot.get_all("Scale()")
        build(snapshot, args.min_cells)
        snapshot.save_manifest()
        for entry in snapshot.manifest["requests"]:
            print(f"{entry['queried_utc']}  {entry['rows']:>7} rows  {entry['file']}")
        print(f"wrote {args.out / 'manifest.json'}")
    elif args.command == "matrix":
        from connectivity_matrix import matrices

        snapshot = Snapshot(args.snapshot)
        links, cover = build(snapshot, args.min_cells)
        chem, gap = matrices(links)
        args.out.mkdir(parents=True, exist_ok=True)
        chem.to_csv(args.out / "rc1_chemical_matrix.csv")
        gap.to_csv(args.out / "rc1_gap_junction_matrix.csv")
        cover.to_csv(args.out / "rc1_class_coverage.csv")
        class_edges(links).to_csv(args.out / "rc1_class_edges.csv", index=False)
        print(f"snapshot taken {snapshot.manifest['created_utc']} from {snapshot.manifest['service']}")
        print(f"wrote rc1_chemical_matrix.csv, rc1_gap_junction_matrix.csv, rc1_class_coverage.csv and "
              f"rc1_class_edges.csv in {args.out}")
    else:
        result = compare(Snapshot(args.old), Snapshot(args.new), args.min_cells)
        args.out.mkdir(parents=True, exist_ok=True)
        result["relabelled"].to_csv(args.out / "rc1_relabelled_cells.csv")
        result["squares"].to_csv(args.out / "rc1_matrix_change.csv", index=False)
        with pd.option_context("display.width", 200, "display.max_rows", 40):
            print(result["counts"].to_string())
            print()
            print(result["changes"].to_string())
            print("\nLargest changes in the class matrices:")
            print(result["squares"].head(15).to_string(index=False))
        print(f"wrote rc1_relabelled_cells.csv and rc1_matrix_change.csv in {args.out}")


if __name__ == "__main__":
    main()
