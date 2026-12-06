"""Analyse one RC1 cell's connections: partners by cell class and link type, synapses per partner, a partner graph.

The tutorial "Analyse cell 180's connections in Python" (source/tutorials/analyze-a-cell-network.md) shows this
file's blocks and runs them one at a time in a Python session. Running the file runs the same blocks in the same
order, so a clean run here is the check that every block on the page works.

Reads RC1's public, read-only services; no account is needed:

* the Network export (GraphML) at ``https://websvc.codepharm.net/RC1/Export/Network/gml``, one edge per partner
  cell and link type;
* the OData service, through ``export_rc1_example.py`` (same folder), one row per structure link.

Usage::

    python analyze_cell_network.py --cell 180 --out .

Writes ``rc1_cell<ID>_network.graphml``, ``rc1_cell<ID>_children.csv``, ``rc1_cell<ID>_links.csv`` and
``rc1_cell<ID>_partners.png`` into the output folder.

Needs ``requests``, ``pandas``, ``networkx`` and ``matplotlib``
(``python -m pip install requests pandas networkx matplotlib``).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to a file; no window needed

import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import pandas as pd  # noqa: E402
import requests  # noqa: E402

from export_rc1_example import export_cell  # noqa: E402

NETWORK_URL = "https://websvc.codepharm.net/RC1/Export/Network/gml"
TIMEOUT_SECONDS = 120

# Link types as the annotators record them, grouped for this analysis. A link is named by its presynaptic half
# (the side that releases transmitter). Every other type (Adherens, Unknown, Touch, ...) is a contact, not a synapse.
LINK_TYPES = {
    "Ribbon Synapse": "ribbon synapse",
    "Conventional": "conventional synapse",
    "BC Conventional Synapse": "BC conventional synapse",
    "Gap Junction": "gap junction",
}
OTHER = "other contact"

# Line colour and style per link type in the figure: style and arrows tell them apart without colour.
EDGE_STYLE = {
    "ribbon synapse": {"color": "#257de0", "style": "solid", "arrows": True},
    "conventional synapse": {"color": "#d95f1e", "style": "dashed", "arrows": True},
    "gap junction": {"color": "#00a888", "style": "dotted", "arrows": False},
}


def download_network(cell_id: int, out_dir: Path) -> Path:
    """Download the cell's one-hop network (the cell, every cell linked to it, and their links) as GraphML."""
    response = requests.get(NETWORK_URL, params={"ids": cell_id, "hops": 1}, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"rc1_cell{cell_id}_network.graphml"
    path.write_bytes(response.content)
    return path


def node_table(graph: nx.MultiDiGraph) -> pd.DataFrame:
    """One row per node: its GraphML node ID, the structure ID and the class label (empty if unclassified).

    A node's ``Label`` is the class on the first line and the structure ID on the last.
    """
    rows = []
    for node, data in graph.nodes(data=True):
        lines = data["Label"].split("\n")
        label = " ".join(lines[:-1]).strip()
        # A few cells carry the text "NULL" as their label; pandas reads it as missing in the CSV files, so do the same.
        rows.append({"Node": node, "CellID": int(lines[-1]), "Class": "" if label == "NULL" else label})
    return pd.DataFrame(rows).set_index("Node")


def partner_links(graph: nx.MultiDiGraph, cell_id: int) -> pd.DataFrame:
    """One row per partner cell and link type, from the edges that touch the cell.

    ``Direction`` is ``out`` (the cell is presynaptic), ``in`` (the partner is) or ``both`` (no direction, as for gap
    junctions). The export writes an undirected edge once each way; those pairs become one ``both`` row. Edges from
    the cell to itself are dropped.
    """
    nodes = node_table(graph)
    me = nodes.index[nodes["CellID"] == cell_id][0]
    rows = []
    for source, target, data in graph.edges(data=True):
        if me not in (source, target) or source == target:
            continue
        partner = target if source == me else source
        if data["Directional"] == "True":
            direction = "out" if source == me else "in"
        else:
            direction = "both"
        rows.append(
            {
                "PartnerID": nodes.at[partner, "CellID"],
                "PartnerClass": nodes.at[partner, "Class"],
                "LinkType": LINK_TYPES.get(data["edgeType"].strip(), OTHER),
                "Direction": direction,
            }
        )
    return pd.DataFrame(rows).drop_duplicates(ignore_index=True)


def synapse_links(cell_id: int, out_dir: Path) -> pd.DataFrame:
    """One row per structure link between the cell and another cell, with the link type and direction.

    Uses ``export_cell`` from export_rc1_example.py, which reads the OData service. Links between two parts of the
    same cell are dropped.
    """
    _, links_path = export_cell(cell_id, out_dir)
    links = pd.read_csv(links_path)
    links = links[links["PartnerCellID"].notna() & (links["PartnerCellID"] != cell_id)].copy()
    # Name each link by its presynaptic half: this cell's child, unless that child is the postsynaptic side.
    presynaptic = links["ChildType"].where(links["ChildType"] != "Postsynapse", links["PartnerChildType"])
    links["LinkType"] = presynaptic.map(LINK_TYPES).fillna(OTHER)
    links["Direction"] = links["Direction"].replace({"bidirectional": "both"})
    links["PartnerCellID"] = links["PartnerCellID"].astype(int)
    links["PartnerCellLabel"] = links["PartnerCellLabel"].fillna("").str.strip()
    return links


def synapses_per_partner(links: pd.DataFrame) -> pd.DataFrame:
    """Count synapses per partner cell: one row per partner, one column per synapse type, plus the total.

    Contacts that are not synapses (``other contact``) are left out.
    """
    synapses = links[links["LinkType"] != OTHER]
    counts = pd.crosstab([synapses["PartnerCellID"], synapses["PartnerCellLabel"]], synapses["LinkType"])
    counts["total"] = counts.sum(axis=1)
    return counts.sort_values(["total", "gap junction"], ascending=False)


def draw_partner_graph(links: pd.DataFrame, cell_id: int, cell_class: str, path: Path, per_row: int = 5) -> Path:
    """Draw the cell's strongest partners top to bottom: inputs above, the cell and its two main gap junction partners
    in the middle, outputs below. The number on each line is the synapse count."""
    def top(link_type: str, direction: str) -> pd.Series:
        chosen = links[(links["LinkType"] == link_type) & (links["Direction"] == direction)]
        return chosen.groupby("PartnerCellID").size().sort_values(ascending=False, kind="stable").head(per_row)

    inputs = top("conventional synapse", "in")
    outputs = top("ribbon synapse", "out")
    coupled = top("gap junction", "both").head(2)
    classes = links.groupby("PartnerCellID")["PartnerCellLabel"].first()

    graph = nx.DiGraph()
    me = f"cell {cell_id}"
    graph.add_node(me, pos=(0.0, 0.0), label=f"CBb6\n{cell_id}" if cell_id == 180 else f"{cell_id}")

    def place(partners: pd.Series, y: float, link_type: str, into_me: bool, xs: list[float] | None = None) -> None:
        if xs is None:
            xs = [i - (len(partners) - 1) / 2 for i in range(len(partners))]
        for x, (partner, count) in zip(xs, partners.items(), strict=False):
            name = f"{link_type} {partner}"
            graph.add_node(name, pos=(x * 1.5, y), label=f"{classes.get(partner) or 'no class'}\n{partner}")
            edge = (name, me) if into_me else (me, name)
            graph.add_edge(*edge, count=int(count), link_type=link_type)

    place(inputs, 1.0, "conventional synapse", into_me=True)
    place(outputs, -1.0, "ribbon synapse", into_me=False)
    side = [-2.0, 2.0][: len(coupled)]
    place(coupled, 0.0, "gap junction", into_me=False, xs=side)

    pos = nx.get_node_attributes(graph, "pos")
    fig, ax = plt.subplots(figsize=(8, 7.5), dpi=150)
    for link_type, style in EDGE_STYLE.items():
        edges = [(u, v) for u, v, d in graph.edges(data=True) if d["link_type"] == link_type]
        nx.draw_networkx_edges(
            graph, pos, edgelist=edges, width=2.5, edge_color=style["color"], style=style["style"],
            arrows=True, arrowstyle="-|>" if style["arrows"] else "-", arrowsize=18, node_size=2600, ax=ax,
        )
        ax.plot([], [], color=style["color"], linestyle=style["style"], linewidth=2.5,
                label=link_type + (" (arrow: direction)" if style["arrows"] else " (no direction)"))
    nx.draw_networkx_nodes(graph, pos, node_size=2600, node_color="white", edgecolors="#444444", linewidths=1.2, ax=ax)
    nx.draw_networkx_nodes(graph, pos, nodelist=[me], node_size=3200, node_color="#e8e8e8", edgecolors="black",
                           linewidths=2, ax=ax)
    nx.draw_networkx_labels(graph, pos, labels=nx.get_node_attributes(graph, "label"), font_size=10, ax=ax)
    edge_labels = {(u, v): d["count"] for u, v, d in graph.edges(data=True)}
    nx.draw_networkx_edge_labels(graph, pos, edge_labels=edge_labels, font_size=11, label_pos=0.45,
                                 bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none"}, ax=ax)
    ax.text(0, 1.45, "Inputs: conventional synapses onto the cell", ha="center", fontsize=12)
    ax.text(0, -1.45, "Outputs: ribbon synapses from the cell", ha="center", fontsize=12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=1, frameon=False, fontsize=11)
    ax.set_xlim(-4.0, 4.0)
    ax.set_ylim(-1.6, 1.6)
    ax.axis("off")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def main() -> None:
    """Run the tutorial's blocks in order."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cell", type=int, default=180, help="RC1 cell (structure) ID; default 180")
    parser.add_argument("--out", type=Path, default=Path("."), help="folder for the files; default: current folder")
    args = parser.parse_args()
    cell_id, out_dir = args.cell, args.out
    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", 10)

    # [download]
    path = download_network(cell_id, out_dir)
    graph = nx.read_graphml(path)
    print(graph.number_of_nodes(), "cells,", graph.number_of_edges(), "edges")
    # [/download]

    # [partners]
    partners = partner_links(graph, cell_id)
    print(partners["PartnerID"].nunique(), "partner cells")
    print(partners.drop_duplicates("PartnerID")["PartnerClass"].replace("", "(no class)").value_counts().head(10))
    # [/partners]

    # [link-types]
    print(partners.groupby(["LinkType", "Direction"])["PartnerID"].nunique())
    # [/link-types]

    # [count]
    links = synapse_links(cell_id, out_dir)
    counts = synapses_per_partner(links)
    print(links.groupby(["LinkType", "Direction"]).size())
    print(counts.head(10))
    # [/count]

    # [by-class]
    by_class = counts.groupby(level="PartnerCellLabel").sum()
    by_class.index = by_class.index.where(by_class.index != "", "(no class)")
    print(by_class.sort_values("total", ascending=False).head(10))
    # [/by-class]

    # [draw]
    cell_class = node_table(graph).set_index("CellID").at[cell_id, "Class"]
    figure = draw_partner_graph(links, cell_id, cell_class, out_dir / f"rc1_cell{cell_id}_partners.png")
    print("Wrote", figure)
    # [/draw]


if __name__ == "__main__":
    main()
