/* Partner explorer for one RC1 cell (tutorials/analyze-a-cell-network.md).
 *
 * Reads the JSON written by media/scripts/cell_network_json.py (data-src on the .cnx element) and draws the cell in
 * the middle with its partner cells grouped by class around it: inputs above, gap junction partners beside, outputs
 * and the rest below. One line per group and contact type joins the group to the cell; line style, arrows and words
 * carry the type, colour only helps. Selecting (click, tap or keyboard focus) a partner shows its contacts and where
 * to find it in Viking. Check boxes filter by contact type. Narrow containers stack the groups and drop the lines.
 * Without JavaScript, or if the data can't be loaded, the still image (data-fallback) is shown instead.
 * Plain JavaScript, no libraries.
 */
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var DASH = { solid: "", dashed: "8 5", dashdot: "10 4 2 4", dotted: "2 4" };
  var CHIPS_SHOWN = 12; // partners shown per group before "Show all"
  var SLOTS = ["top-left", "top-right", "middle-left", "middle-right", "bottom-left", "bottom-right"];

  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "text") { node.textContent = attrs[k]; } else { node.setAttribute(k, attrs[k]); }
    });
    (children || []).forEach(function (c) { if (c) { node.appendChild(c); } });
    return node;
  }

  function svg(tag, attrs) {
    var node = document.createElementNS(SVGNS, tag);
    Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    return node;
  }

  function plural(n, one, many) { return n + " " + (n === 1 ? one : (many || one + "s")); }

  /* A short line sample in the type's style, with an arrowhead when the type has a direction. */
  function sample(type) {
    var s = svg("svg", { width: "36", height: "12", viewBox: "0 0 36 12", "aria-hidden": "true",
      focusable: "false", "class": "cnx-sample" });
    s.appendChild(svg("line", { x1: "1", y1: "6", x2: type.direction === "both" ? "35" : "27", y2: "6",
      stroke: type.colour, "stroke-width": "3", "stroke-dasharray": DASH[type.style] }));
    if (type.direction !== "both") {
      s.appendChild(svg("path", { d: "M27 1 L35 6 L27 11 Z", fill: type.colour }));
    }
    return s;
  }

  function typeWords(type, n) {
    // "16 ribbon synapses onto cell 410", "3 gap junctions"
    var w = type.words;
    var name = type.name;
    return n + " " + (n === 1 ? w : w.replace(name, name + "s"));
  }

  function shortWords(type, n) {
    var name = type.name.replace(/ synapse$/, "");
    if (type.direction === "both") { return plural(n, name); }
    return n + " " + name + " " + type.direction;
  }

  function build(root, data) {
    var cellId = data.cell.id;
    var types = {};
    data.types.forEach(function (t) { types[t.key] = t; });
    var shown = {};
    data.types.forEach(function (t) { shown[t.key] = true; });
    var selected = null;

    root.textContent = "";
    root.classList.add("cnx-ready");

    /* Filters */
    var filters = el("fieldset", { "class": "cnx-filters" }, [el("legend", { text: "Show contact types" })]);
    data.types.forEach(function (t) {
      var total = data.partners.reduce(function (a, p) { return a + (p.contacts[t.key] || 0); }, 0);
      var box = el("input", { type: "checkbox", checked: "checked", "data-type": t.key });
      box.addEventListener("change", function () { shown[t.key] = box.checked; refresh(); });
      filters.appendChild(el("label", { "class": "cnx-filter" }, [box, sample(t),
        el("span", { text: t.words.charAt(0).toUpperCase() + t.words.slice(1) + " (" + total + ")" })]));
    });
    root.appendChild(filters);

    /* Diagram: groups around the cell, lines in an SVG layer behind them. */
    var diagram = el("div", { "class": "cnx-diagram" });
    var lines = svg("svg", { "class": "cnx-lines", "aria-hidden": "true", focusable: "false" });
    diagram.appendChild(lines);
    var centre = el("div", { "class": "cnx-cell", role: "img",
      "aria-label": "Cell " + cellId + ", " + data.cell.label + ", in the middle; its partner cells are grouped around it" },
      [el("strong", { text: (data.cell.label.indexOf("Aii") >= 0 ? "AII" : data.cell.label) }),
       el("span", { text: String(cellId) })]);
    diagram.appendChild(centre);

    var groupViews = [];
    data.groups.forEach(function (g) {
      var partners = data.partners.filter(function (p) { return p.group === g.key; });
      if (!partners.length) { return; }
      var nameId = "cnx-g-" + g.key;
      var box = el("div", { "class": "cnx-group cnx-" + g.slot, role: "group", "aria-labelledby": nameId });
      box.appendChild(el("p", { "class": "cnx-group-name", id: nameId, text: g.name }));
      var summary = el("ul", { "class": "cnx-summary" });
      box.appendChild(summary);
      var chips = el("div", { "class": "cnx-chips" });
      box.appendChild(chips);
      var more = el("button", { type: "button", "class": "cnx-more", "aria-expanded": "false" });
      box.appendChild(more);
      var view = { group: g, partners: partners, box: box, summary: summary, chips: chips, more: more,
        expanded: false, buttons: [] };
      more.addEventListener("click", function () { view.expanded = !view.expanded; refresh(); });
      partners.forEach(function (p) {
        var total = Object.keys(p.contacts).reduce(function (a, k) { return a + p.contacts[k]; }, 0);
        var main = types[Object.keys(p.contacts).sort(function (a, b) { return p.contacts[b] - p.contacts[a]; })[0]];
        var b = el("button", { type: "button", "class": "cnx-chip cnx-style-" + main.style, "aria-pressed": "false",
          "aria-label": p.id + ", " + (p.label || "no class") + ", " + plural(total, "contact"),
          style: "border-color:" + main.colour },
          [el("span", { "class": "cnx-chip-id", text: String(p.id) }),
           el("span", { "class": "cnx-chip-n", "aria-hidden": "true", text: String(total) })]);
        b.addEventListener("click", function () { select(p, b, box); });
        b.addEventListener("focus", function () { select(p, b, box); });
        chips.appendChild(b);
        view.buttons.push({ partner: p, button: b });
      });
      diagram.appendChild(box);
      groupViews.push(view);
    });
    root.appendChild(diagram);

    /* Details of the selected partner. */
    var details = el("div", { "class": "cnx-details", "aria-live": "polite" });
    root.appendChild(details);
    var note = el("p", { "class": "cnx-note", text: "Data: RC1 OData, " + data.date + ". " +
      plural(data.partners.length, "partner cell") + "; adherens junctions, touches and unknown contacts are left out. " +
      "A chip's number is its contacts with cell " + cellId + "; its border is its most common contact type." });
    root.appendChild(note);

    function visibleContacts(p) {
      return Object.keys(p.contacts).filter(function (k) { return shown[k]; });
    }

    function showPlaceholder() {
      details.textContent = "";
      details.appendChild(el("p", { text: "Select a partner cell (click, tap, or Tab to it) to see its contacts " +
        "with cell " + cellId + " and where to find it in Viking." }));
    }

    function select(p, button, groupBox) {
      // Narrow (stacked) layout: show the details under the partner's group, where the reader is looking.
      if (getComputedStyle(lines).display === "none") { groupBox.appendChild(details); }
      else if (details.parentNode !== root) { root.insertBefore(details, note); }
      if (selected && selected.button !== button) { selected.button.setAttribute("aria-pressed", "false"); }
      selected = { partner: p, button: button };
      button.setAttribute("aria-pressed", "true");
      var loc = p.location;
      var total = Object.keys(p.contacts).reduce(function (a, k) { return a + p.contacts[k]; }, 0);
      var group = data.groups.filter(function (g) { return g.key === p.group; })[0];
      details.textContent = "";
      details.appendChild(el("p", { "class": "cnx-details-title" }, [
        el("strong", { text: "Cell " + p.id }),
        document.createTextNode(", " + (p.label ? "class label " + p.label : "no class label") +
          " (" + group.name + " group): " + plural(total, "contact") + " with cell " + cellId)]));
      var list = el("ul", { "class": "cnx-contacts" });
      data.types.forEach(function (t) {
        if (p.contacts[t.key]) { list.appendChild(el("li", {}, [sample(t), el("span", { text: typeWords(t, p.contacts[t.key]) })])); }
      });
      details.appendChild(list);
      if (loc) {
        var link = "viking://open?volumeName=" + data.volume + "&location=" + loc.id;
        var pos = "X: " + loc.x + " Y: " + loc.y + " Z: " + loc.z + " DS: 2";
        var copy = el("button", { type: "button", "class": "cnx-copy", text: "Copy position" });
        copy.addEventListener("click", function () {
          var done = function () { copy.textContent = "Copied"; };
          if (navigator.clipboard) { navigator.clipboard.writeText(pos).then(done, function () {}); }
        });
        details.appendChild(el("p", {}, [
          document.createTextNode("Visit it in Viking: "),
          el("a", { href: link, text: link }),
          document.createTextNode(" (location " + loc.id + ", on cell " + p.id + "'s side of one contact, section " +
            loc.z + "), or press Ctrl+G in Viking with " + data.volume + " open and paste ")]));
        details.appendChild(el("p", { "class": "cnx-pos" }, [el("code", { text: pos }), copy]));
      }
    }

    function refresh() {
      groupViews.forEach(function (v) {
        var counts = {};
        var visible = 0;
        v.buttons.forEach(function (entry, i) {
          var keys = visibleContacts(entry.partner);
          var on = keys.length > 0;
          keys.forEach(function (k) { counts[k] = (counts[k] || 0) + entry.partner.contacts[k]; });
          if (on) { visible += 1; }
          entry.button.hidden = !on || (!v.expanded && visible > CHIPS_SHOWN);
        });
        v.visibleTypes = data.types.filter(function (t) { return counts[t.key]; });
        v.summary.textContent = "";
        v.summary.appendChild(el("li", { text: plural(visible, "cell") + (visible < v.partners.length ?
          " of " + v.partners.length + " shown" : "") }));
        v.visibleTypes.forEach(function (t) {
          v.summary.appendChild(el("li", {}, [sample(t), el("span", { text: shortWords(t, counts[t.key]) })]));
        });
        v.more.hidden = visible <= CHIPS_SHOWN;
        v.more.setAttribute("aria-expanded", v.expanded ? "true" : "false");
        v.more.textContent = v.expanded ? "Show the first " + CHIPS_SHOWN : "Show all " + visible;
      });
      if (selected && !visibleContacts(selected.partner).length) {
        selected.button.setAttribute("aria-pressed", "false");
        selected = null;
        root.insertBefore(details, note);
        showPlaceholder();
      }
      drawLines();
    }

    /* One line per group and visible contact type, from the group's edge to the cell's rim. */
    function drawLines() {
      while (lines.firstChild) { lines.removeChild(lines.firstChild); }
      if (getComputedStyle(lines).display === "none") { return; }
      var frame = diagram.getBoundingClientRect();
      lines.setAttribute("width", frame.width);
      lines.setAttribute("height", frame.height);
      var defs = svg("defs", {});
      lines.appendChild(defs);
      data.types.forEach(function (t) {
        var m = svg("marker", { id: "cnx-arrow-" + t.key, viewBox: "0 0 10 10", refX: "9", refY: "5",
          markerWidth: "5", markerHeight: "5", orient: "auto-start-reverse" });
        m.appendChild(svg("path", { d: "M0 0 L10 5 L0 10 Z", fill: t.colour }));
        defs.appendChild(m);
      });
      var c = centre.getBoundingClientRect();
      var cx = c.left + c.width / 2 - frame.left;
      var cy = c.top + c.height / 2 - frame.top;
      var r = c.width / 2 + 4;
      groupViews.forEach(function (v) {
        var b = v.box.getBoundingClientRect();
        var left = b.left - frame.left, top = b.top - frame.top;
        // Start on the group's side that faces the cell.
        var ax = Math.max(left, Math.min(cx, left + b.width));
        var ay = Math.max(top, Math.min(cy, top + b.height));
        if (v.group.slot.indexOf("middle") === 0) { ax = cx < left ? left : left + b.width; ay = top + 24; }
        var dx = cx - ax, dy = cy - ay, len = Math.sqrt(dx * dx + dy * dy) || 1;
        var ux = dx / len, uy = dy / len;
        var n = v.visibleTypes.length;
        v.visibleTypes.forEach(function (t, i) {
          var off = (i - (n - 1) / 2) * 9;
          var px = -uy * off, py = ux * off;
          var x1 = ax + px, y1 = ay + py, x2 = cx - ux * r + px, y2 = cy - uy * r + py;
          var line = svg("line", { x1: x1, y1: y1, x2: x2, y2: y2, stroke: t.colour, "stroke-width": "3",
            "stroke-dasharray": DASH[t.style] });
          if (t.direction === "in") { line.setAttribute("marker-end", "url(#cnx-arrow-" + t.key + ")"); }
          if (t.direction === "out") { line.setAttribute("marker-start", "url(#cnx-arrow-" + t.key + ")"); }
          lines.appendChild(line);
        });
      });
    }

    showPlaceholder();
    refresh();
    if (window.ResizeObserver) { new ResizeObserver(drawLines).observe(diagram); }
    else { window.addEventListener("resize", drawLines); }
  }

  function fallback(root, message) {
    var img = root.getAttribute("data-fallback");
    root.textContent = "";
    root.appendChild(el("p", { text: message }));
    if (img) {
      root.appendChild(el("img", { src: img, alt: root.getAttribute("data-alt") || "", "class": "cnx-still" }));
    }
  }

  function init(root) {
    fetch(root.getAttribute("data-src"))
      .then(function (r) { if (!r.ok) { throw new Error(r.status); } return r.json(); })
      .then(function (data) { build(root, data); })
      .catch(function () { fallback(root, "The interactive explorer could not load its data; this is the same summary as a still image."); });
  }

  function start() { Array.prototype.forEach.call(document.querySelectorAll(".cnx[data-src]"), init); }
  if (document.readyState === "loading") { document.addEventListener("DOMContentLoaded", start); } else { start(); }
}());
