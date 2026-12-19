"""Map the gap-junction coupling network of one RC1 cell class, with how much of it is linked.

Reads Viking's public, read-only OData service for RC1; no account is needed. A gap junction counts as coupling only
when it is linked: a structure link joins the gap junction on one cell to the gap junction on the partner cell. A link
between two gap junctions on the same cell (a self link, e.g. a keyhole) is not coupling: it adds no edge, and its
two halves are counted apart as self gap junctions, not as unlinked ones. For
every cell of the class the script lists its gap junctions, the share linked, and its partners; it writes the
network as an edge list (one row per coupled cell pair, weighted by the number of linked gap junctions) that
NetworkX, R igraph, Cytoscape or Gephi can read. Every number comes from the service when the script runs.

Usage::

    python gap_junction_network.py --label "GAC Aii" --partner-prefix CBb --out . --figure

writes ``rc1_<label>_gj_cells.csv`` (one row per cell of the class), ``rc1_<label>_gj_edges.csv`` (one row per
coupled cell pair), ``rc1_<label>_gj_partner_classes.csv`` (per partner class: links, cells, and that class's own
linked share) and with ``--figure`` ``rc1_<label>_gj_cells.png``. Needs ``requests`` and ``pandas`` (``matplotlib``
too for ``--figure``) and ``connectivity_matrix.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the
same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from compare_cell_class import label_stem, tracing_extent
from connectivity_matrix import GAP, matrix_links


# [edges]
def coupling_edges(links: pd.DataFrame, label: str) -> pd.DataFrame:
    """Coupled cell pairs with at least one cell of the class: one row per pair, ``Links`` linked gap junctions.

    ``CellA`` is always the class's cell; a pair of two cells of the class is listed once, lower ID first.
    """
    gaps = links[links["Kind"] == "gap junction"]
    gaps = gaps[(gaps["PreClass"] == label) | (gaps["PostClass"] == label)]
    flip = (gaps["PreClass"] != label) | ((gaps["PostClass"] == label) & (gaps["PostCell"] < gaps["PreCell"]))
    a = gaps["PreCell"].where(~flip, gaps["PostCell"])
    b = gaps["PostCell"].where(~flip, gaps["PreCell"])
    pairs = pd.DataFrame({"CellA": a, "ClassA": label, "CellB": b,
                          "ClassB": gaps["PostClass"].where(~flip, gaps["PreClass"])})
    return (pairs.groupby(["CellA", "ClassA", "CellB", "ClassB"]).size().rename("Links").reset_index()
            .sort_values(["CellA", "Links"], ascending=[True, False]).reset_index(drop=True))
# [/edges]


def partner_group(cls: pd.Series, label: str, prefix: str) -> pd.Series:
    """Same class, the partner group (labels starting with ``prefix``), or other."""
    return cls.map(lambda c: "same class" if c == label else (f"{prefix}*" if c.startswith(prefix) else "other"))


# [cells]
def cell_table(edges: pd.DataFrame, children: pd.DataFrame, label: str, prefix: str) -> pd.DataFrame:
    """One row per cell of the class: how far it was traced, its gap junctions, the share linked, and its partners.

    Self gap junctions (linked to a gap junction on the same cell, e.g. a keyhole) are counted in ``SelfGJ`` and
    left out of ``GapJunctions``, ``Linked`` and ``Linked %``: they are neither coupling nor an unlinked contact.
    """
    gaps = children[(children["Class"] == label) & (children["Type"] == GAP)]
    own = gaps[~gaps["SelfLinked"]]
    table = own.groupby("Cell").agg(GapJunctions=("Counted", "size"), Linked=("Counted", "sum"))
    table = table.join(gaps.groupby("Cell")["SelfLinked"].sum().rename("SelfGJ"))
    table["Linked %"] = (100 * table["Linked"] / table["GapJunctions"]).round()
    both = pd.concat([edges, edges[edges["ClassB"] == label].rename(columns={"CellA": "CellB", "CellB": "CellA"})])
    both = both.assign(Group=partner_group(both["ClassB"], label, prefix))
    links = both.pivot_table(index="CellA", columns="Group", values="Links", aggfunc="sum", fill_value=0)
    cells = both.pivot_table(index="CellA", columns="Group", values="CellB", aggfunc="nunique", fill_value=0)
    groups = ["same class", f"{prefix}*", "other"]
    table = table.join(links.reindex(columns=groups, fill_value=0).add_prefix("Links to "))
    table = table.join(cells.reindex(columns=groups, fill_value=0).add_prefix("Cells, "))
    table = tracing_extent(table.index.tolist())[["MinZ", "MaxZ", "Locations"]].join(table)
    return table.fillna(0).astype({c: int for c in table.columns if c != "Linked %"})
# [/cells]


# [partners]
def partner_classes(edges: pd.DataFrame, children: pd.DataFrame, label: str) -> pd.DataFrame:
    """Per partner class: linked gap junctions with the class, partner cells, and that class's own coverage.

    ``Class GJ linked %`` is the share of all the partner class's gap junctions that are linked to anything: when it
    is low, the class's coupling to the class you asked about may be missing, not absent. Self gap junctions are
    left out of ``Class GJ``.
    """
    rows = edges.groupby("ClassB").agg(Links=("Links", "sum"), Cells=("CellB", "nunique"))
    same = edges[edges["ClassB"] == label]
    if len(same):  # a pair within the class has a cell of the class on both sides
        rows.loc[label, "Cells"] = len(set(same["CellA"]) | set(same["CellB"]))
    gaps = children[(children["Type"] == GAP) & ~children["SelfLinked"]].groupby("Class").agg(
        **{"Class GJ": ("Counted", "size"), "Class GJ linked %": ("Counted", "mean"),
           "Class cells with GJ": ("Cell", "nunique")})
    gaps["Class GJ linked %"] = (100 * gaps["Class GJ linked %"]).round()
    table = rows.join(gaps)
    table["Cells coupled %"] = (100 * table["Cells"] / table["Class cells with GJ"]).round()
    return table.sort_values("Links", ascending=False)
# [/partners]


def components(edges: pd.DataFrame, label: str) -> list[set[int]]:
    """Groups of cells of the class joined to each other by gap junctions within the class, largest first."""
    group: dict[int, int] = {}

    def find(x: int) -> int:
        while group.setdefault(x, x) != x:
            group[x] = group[group[x]]
            x = group[x]
        return x

    for a, b in edges.loc[edges["ClassB"] == label, ["CellA", "CellB"]].itertuples(index=False):
        group[find(a)] = find(b)
    found: dict[int, set[int]] = {}
    for cell in list(group):
        found.setdefault(find(cell), set()).add(cell)
    return sorted(found.values(), key=len, reverse=True)


def draw(cells: pd.DataFrame, label: str, prefix: str, path: Path) -> None:
    """One horizontal bar per cell, its gap junctions split by partner group and unlinked, most traced at the top."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 12
    import matplotlib.pyplot as plt

    order = cells.sort_values("Locations").index
    parts = [(f"Links to same class", "same class", "#0072B2", ""),
             (f"Links to {prefix}*", f"{prefix}*", "#E69F00", "//"),
             ("Links to other", "other labels", "#009E73", ".."),
             (None, "unlinked", "white", "")]
    fig, ax = plt.subplots(figsize=(8, max(4, 0.17 * len(order) + 1.5)))
    left = pd.Series(0, index=order)
    for column, name, colour, hatch in parts:
        # A gap junction linked to two partners is counted once per link; unlinked ones have none.
        values = (cells.loc[order, "GapJunctions"] - cells.loc[order, "Linked"]) if column is None \
            else cells.loc[order, column]
        ax.barh(range(len(order)), values, left=left, color=colour, hatch=hatch, edgecolor="black", linewidth=0.4,
                height=0.8, label=name)
        left += values
    ax.set_yticks(range(len(order)), [f"{c}" for c in order], fontsize=7)
    ax.set_xlabel("gap junctions")
    ax.set_ylabel("cell (least traced at the bottom)")
    ax.set_title(f"RC1 {label}: gap junctions per cell by partner", fontsize=13, loc="left")
    ax.legend(frameon=False, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(-0.6, len(order) - 0.4)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help='class label, e.g. "GAC Aii"')
    parser.add_argument("--partner-prefix", default="CBb",
                        help="labels starting with this form the partner group in the per-cell table (default CBb)")
    parser.add_argument("--figure", action="store_true", help="also draw gap junctions per cell (needs matplotlib)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    label, prefix = args.label, args.partner_prefix
    links, children = matrix_links(min_cells=1)  # every label is its own class
    if not (children["Class"] == label).any():
        parser.error(f"no cell labelled {label!r} has contacts; labels must match exactly, including case and spaces")
    edges = coupling_edges(links, label)
    cells = cell_table(edges, children, label, prefix)
    partners = partner_classes(edges, children, label)
    groups = components(edges, label)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"rc1_{label_stem(label)}"
    cells.to_csv(f"{stem}_gj_cells.csv")
    edges.to_csv(f"{stem}_gj_edges.csv", index=False)
    partners.to_csv(f"{stem}_gj_partner_classes.csv")
    total, linked, own = cells["GapJunctions"].sum(), cells["Linked"].sum(), cells["SelfGJ"].sum()
    print(f"{label}: {len(cells)} cells with gap junctions, {total} gap junctions, {linked} linked "
          f"({100 * linked / max(total, 1):.0f} %), {len(edges)} coupled cell pairs; "
          f"{own} self gap junctions (linked to their own cell) left out, on {(cells['SelfGJ'] > 0).sum()} cells")
    alone = len(cells) - sum(map(len, groups))
    print(f"coupled groups within the class: {len(groups)}, sizes {[len(g) for g in groups]}; "
          f"{alone} cells with gap junctions have no linked partner of their own class")
    with pd.option_context("display.width", 220, "display.max_columns", 30, "display.max_rows", 400):
        print("\nPartner classes:")
        print(partners.to_string())
        print("\nCells of the class, most traced first:")
        print(cells.sort_values("Locations", ascending=False).to_string())
    print(f"wrote {stem.name}_gj_cells.csv, {stem.name}_gj_edges.csv and {stem.name}_gj_partner_classes.csv "
          f"in {args.out}")
    if args.figure:
        draw(cells, label, prefix, Path(f"{stem}_gj_cells.png"))
        print(f"wrote {stem}_gj_cells.png")


if __name__ == "__main__":
    main()
