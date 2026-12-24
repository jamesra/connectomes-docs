"""Render the mesh Hamr exports for a cell, as the picture on the Hamr how-to page.

Input:  the combined COLLADA file of a command-line export (enlarged: 1 unit = 1 um of tissue)
            Hamr.exe -s 4568 -e RC1 -o <folder> -q      ->  <folder>/BajajMultitest.dae
Output: a PNG with the cell seen along Z (the section stack) and from the side, coloured by structure type.

    python hamr_mesh_figure.py <folder>/BajajMultitest.dae hamr_rc1_4568.png
"""
import sys
import xml.etree.ElementTree as ET

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch

NS = {"c": "http://www.collada.org/2008/03/COLLADASchema"}
CELL_COLOR = "#8a8f98"  # chosen by eye: grey cell, so the coloured child structures stand out
# Okabe-Ito colour-blind-safe set; every other child type shares the last colour.
TYPE_COLORS = {
    "Ribbon Synapse": "#009E73",
    "Postsynapse": "#E69F00",
    "BC Conventional Synapse": "#0072B2",
    "Gap Junction": "#D55E00",
}
OTHER_COLOR = "#CC79A7"
LIGHT = np.array([0.3, -0.4, 0.87])  # chosen by eye


def read_meshes(path):
    """[(structure type, vertices, triangle indices)] for every node, with its translation applied."""
    root = ET.parse(path).getroot()
    geometries = {}
    for geometry in root.iterfind(".//c:geometry", NS):
        mesh = geometry.find("c:mesh", NS)
        sources = {s.get("id"): s for s in mesh.findall("c:source", NS)}
        vertices = mesh.find("c:vertices", NS)
        position_id = vertices.find("c:input[@semantic='POSITION']", NS).get("source").lstrip("#")
        positions = np.array(sources[position_id].find("c:float_array", NS).text.split(), float).reshape(-1, 3)
        triangles = []
        for block in mesh.findall("c:triangles", NS):
            inputs = block.findall("c:input", NS)
            stride = max(int(i.get("offset")) for i in inputs) + 1
            offset = next(int(i.get("offset")) for i in inputs if i.get("semantic") == "VERTEX")
            index = np.array(block.find("c:p", NS).text.split(), int).reshape(-1, stride)
            triangles.append(index[:, offset].reshape(-1, 3))
        if triangles:
            geometries[geometry.get("id")] = (positions, np.vstack(triangles))

    nodes = {node.get("id"): node for node in root.iterfind(".//c:library_nodes//c:node", NS)}
    meshes = []

    def walk(node, origin):
        for translate in node.findall("c:translate", NS):
            origin = origin + np.array(translate.text.split(), float)
        for matrix in node.findall("c:matrix", NS):
            origin = origin + np.array(matrix.text.split(), float).reshape(4, 4)[:3, 3]
        for instance in node.findall("c:instance_geometry", NS):
            key = instance.get("url").lstrip("#")
            if key in geometries:
                positions, triangles = geometries[key]
                kind = node.get("name", "").split("-", 1)[-1]
                meshes.append((kind, positions + origin, triangles))
        for child in node.findall("c:node", NS):
            walk(child, origin)
        for instance in node.findall("c:instance_node", NS):
            walk(nodes[instance.get("url").lstrip("#")], origin)

    for scene in root.iterfind(".//c:visual_scene", NS):
        for node in scene.findall("c:node", NS):
            walk(node, np.zeros(3))
    return meshes


def draw(axis, meshes, plane, depth, title):
    """Paint the triangles far to near on the two axes in ``plane``; ``depth`` is the viewing axis."""
    polygons, colors, order = [], [], []
    for kind, vertices, triangles in meshes:
        corners = vertices[triangles]
        normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        length = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = normals / np.where(length == 0, 1, length)
        shade = 0.55 + 0.45 * np.abs(normals @ LIGHT / np.linalg.norm(LIGHT))  # chosen by eye
        base = CELL_COLOR if kind == "Cell" else TYPE_COLORS.get(kind, OTHER_COLOR)
        polygons.append(corners[:, :, plane])
        colors.append(np.outer(shade, matplotlib.colors.to_rgb(base)))
        order.append(corners[:, :, depth].mean(axis=1))
    polygons, colors, order = np.vstack(polygons), np.vstack(colors), np.concatenate(order)
    far_to_near = np.argsort(order)
    axis.add_collection(PolyCollection(polygons[far_to_near], facecolors=colors[far_to_near],
                                       edgecolors="face", linewidths=0.2))
    axis.autoscale_view()
    axis.set_aspect("equal")
    axis.set_title(title)
    axis.set_xlabel("µm")
    axis.set_ylabel("µm")


def main(source, target):
    meshes = read_meshes(source)
    every = np.vstack([vertices for _, vertices, _ in meshes])
    extent = every.max(axis=0) - every.min(axis=0)
    print(f"{len(meshes)} objects, {sum(len(t) for _, _, t in meshes)} triangles, size x y z (um): "
          + " ".join(f"{v:.1f}" for v in extent))
    figure, (top, side) = plt.subplots(1, 2, figsize=(12, 6), dpi=150,  # sizes chosen by eye
                                       width_ratios=[extent[0], extent[0]])
    draw(top, meshes, [0, 1], 2, "Seen along the section stack")
    draw(side, meshes, [0, 2], 1, "Seen from the side (up is depth)")
    present = {kind for kind, _, _ in meshes}
    handles = [Patch(color=CELL_COLOR, label="Cell")]
    handles += [Patch(color=color, label=kind) for kind, color in TYPE_COLORS.items() if kind in present]
    handles.append(Patch(color=OTHER_COLOR, label="Other structures"))
    figure.legend(handles=handles, loc="lower center", ncols=len(handles), frameon=False)
    figure.tight_layout(rect=(0, 0.06, 1, 1))
    figure.savefig(target)


if __name__ == "__main__":
    main(*sys.argv[1:])
