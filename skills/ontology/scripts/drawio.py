#!/usr/bin/env python3
"""Build and edit multi-page Draw.io files for the ontology skill. Standard library only.

Library use (from a generator script in the scratchpad):

    import sys; sys.path.insert(0, "<skill dir>/scripts")
    from drawio import Diagram
    d = Diagram.load("v3.drawio")            # or Diagram.new(PAGES)
    p = d.page("Ontology")
    y = p.bottom() + 80                      # start a new section under the last one
    p.panel("l2", "Layer 2 · who pays", 40, y, 1400, 300)       # one section = one panel = one doc part
    p.box("l2_partner", "<b>Partner</b>", 40, 80, parent="l2")
    p.box("l2_billing", "<b>Billing company</b>", 320, 80, kind="added", parent="l2")
    p.edge("l2e1", "l2_partner", "l2_billing", "pays as", parent="l2")
    d.save("v4.drawio")
    for issue in d.lint(): print(issue)

Shapes carry the meaning (see references/style.md, Visual rules): cylinder() table or rows, doc()
context file, agent() hexagon, person() a human, goal() ellipse, decision() rhombus, query() funnel,
group(bars=N) "many of these", kind="missing" dashed red for missing today, rule() the one-line
rule bar, key() the legend chip row. Labels stay under WORD_CAP words; lint flags longer ones.

Command line:

    drawio.py new OUT.drawio                          empty file with the five standard pages
    drawio.py info FILE                               pages, section prefixes, bottom y per section
    drawio.py lint FILE                               duplicate ids, broken links, overflow, overlaps,
                                                      arrows from table rows, lines on top of each other,
                                                      lines along a box border, wordy boxes,
                                                      unpinned arrows to containers, duplicate titles
    drawio.py shift FILE PAGE PREFIX DY [-o OUT]      move a section down (or up, negative DY)
    drawio.py remove FILE PAGE PREFIX [-o OUT]        delete a section
    drawio.py excerpt FILE PAGE PREFIX[,PREFIX] OUT   one-page file with only those sections, to render

Sections: every cell id starts with "<prefix>_" (l1_, l2_, v3_, x4_, db_, v3db_, map_, wf2_ ...),
so a section can be found, moved or redrawn without touching the rest of the page.
"""

from __future__ import annotations

import argparse
import copy
import html
import re
import sys
import xml.etree.ElementTree as ET
from typing import Iterable

PAGES = ["Ontology", "Explanations", "Database fields", "Database map", "Workflows"]

# Default palette (light). Brand blue is #2E62D1. Swap these values to use your own brand.
INK, PAPER = "#14131B", "#FFFFFF"
BRAND, PRIMARY_D, PRIMARY_L, TINT = "#2E62D1", "#3A5FB5", "#7BA3E8", "#DBE5F7"
G100, G200, G300, G500, G700 = "#EFF1F5", "#E4E7ED", "#CDD2DB", "#5F6470", "#2D3038"
OK, WARN = "#217F52", "#8A5A0B"
# Derived tints: an amber and a green over paper, and one muted red
# (semantic exception: the palette has no error colour). Every fill keeps text at 4.5:1 or more.
AMBER_T, GREEN_T, RED_T, RED = "#F9ECD6", "#D9F0E5", "#F6DEDB", "#A63D3D"

# Fill / stroke / font per meaning. The colour table in references/style.md mirrors this one.
COLORS: dict[str, tuple[str, str]] = {
    "today": (TINT, PRIMARY_D),  # light blue: exists today / carried from the layer above
    "added": (AMBER_T, WARN),  # amber: added or changed (in this layer)
    "new": (GREEN_T, OK),  # green: new
    "track": (PRIMARY_L, PRIMARY_D),  # mid blue: change tracking
    "external": (G700, G700),  # charcoal, white text: external system
    "issue": (RED_T, RED),  # muted red: the issue today
    "missing": (RED_T, RED),  # muted red, dashed: missing today
    "remove": (RED_T, RED),  # muted red, italic: a field or table to remove
    "lookup": (G200, G500),  # grey: lookups, neutral notes, Gone in v3
    "plain": (PAPER, G500),  # white: example values, workflow steps
    "brand": (BRAND, PRIMARY_D),  # brand blue, white text: goals, the one-line rule bar
}
FONT = {"external": PAPER, "brand": PAPER}
KIND_EXTRA = {"missing": "dashed=1;", "remove": "fontStyle=2;"}


def paint(kind: str) -> str:
    """Style fragment for a meaning colour: fill, stroke, font colour (and dashes for missing)."""
    fill, stroke = COLORS[kind]
    return f"fillColor={fill};strokeColor={stroke};fontColor={FONT.get(kind, INK)};" + KIND_EXTRA.get(kind, "")


BASE = "rounded=1;whiteSpace=wrap;html=1;fontSize={size};"
TEXT = "text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize={size};"
EDGE = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;fontSize=11;strokeWidth=1.5;"
    f"jumpStyle=arc;jumpSize=6;labelBackgroundColor={PAPER};strokeColor={G700};fontColor={INK};"
)

# Shape vocabulary: the shape carries the meaning, the label only names it.
SHAPES: dict[str, str] = {
    "box": "rounded=1;",
    "cylinder": "shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=12;",  # database table / rows
    "doc": "shape=note;size=16;",  # context file
    "agent": "shape=hexagon;perimeter=hexagonPerimeter2;fixedSize=1;size=18;fontStyle=1;",  # agent
    "person": "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;outlineConnect=0;",  # a human
    "goal": "ellipse;fontStyle=1;",  # goal / outcome
    "decision": "rhombus;",  # decision
    "query": "shape=trapezoid;perimeter=trapezoidPerimeter;fixedSize=1;size=24;flipV=1;",  # query / filter
}
SHAPE_DEFAULT = {"cylinder": "today", "doc": "plain", "agent": "today", "person": "plain", "goal": "brand",
                 "decision": "plain", "query": "lookup", "box": "today"}
SHAPE_SIZE = {"cylinder": (160, 90), "doc": (160, 80), "agent": (150, 70), "person": (30, 60), "goal": (200, 70),
              "decision": (160, 100), "query": (180, 80), "box": (200, 70)}
GROUP = "rounded=1;arcSize=4;container=1;verticalAlign=top;align=left;spacingLeft=12;spacingTop=6;fontStyle=1;"
NO_CAP = "ontoNoCap=1;"  # marks the rule bar and workflow field chips so the word-count lint skips them
WORD_CAP = 12
TABLE = (
    "swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize={head};horizontalStack=0;"
    "resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=0;marginBottom=0;html=1;whiteSpace=wrap;fontSize=12;"
)
ROW = (
    "text;html=1;align=left;verticalAlign=middle;spacingLeft=8;fontSize=11;whiteSpace=wrap;overflow=hidden;"
    "rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;strokeColor=none;"
)
PANEL = ("swimlane;whiteSpace=wrap;html=1;startSize=36;fontSize=14;fontStyle=1;rounded=1;arcSize=1;"
         f"fillColor={PAPER};strokeColor={G300};fontColor={INK};")
CELL = f"rounded=0;whiteSpace=wrap;html=1;fontSize=11;strokeColor={G500};fontColor={INK};"

# Row origins for table(): which colour a field row gets.
ROW_FILL = {
    "today": f"fillColor={TINT};",
    "added": f"fillColor={AMBER_T};",
    "new": f"fillColor={GREEN_T};",
    "remove": f"fillColor={RED_T};fontStyle=2;",
    "external": f"fillColor={G700};fontColor={PAPER};",
    "plain": f"fillColor={PAPER};",
    "section": f"fontStyle=1;fillColor={G200};fontColor={G700};",
}

# Cell kinds for grid(): example database rows.
GRID_FILL = {
    "h": f"fillColor={G200};fontStyle=1;",
    "v": f"fillColor={PAPER};",
    "empty": f"fillColor={G100};fontStyle=2;fontColor={G500};",
    "today": f"fillColor={TINT};",
    "added": f"fillColor={AMBER_T};",
    "new": f"fillColor={GREEN_T};",
}

TEXT_SIZES = {"title": 24, "head": 18, "sub": 13, "note": 12, "body": 13}

# Route checks in lint(), in px.
SAME_LINE = 3  # two segments this close and parallel count as one line
OVERLAP_MIN = 20  # shared length that makes two lines unreadable
BORDER_GAP = 6  # a segment this close to a box side runs along it
BORDER_MIN = 20  # length along the side that counts

Rect = tuple[float, float, float, float]  # x0, y0, x1, y1 (absolute)
Seg = tuple[float, float, float, float]  # x0, y0, x1, y1, axis-aligned


def _fmt(n: float) -> str:
    return str(int(n)) if float(n).is_integer() else f"{n:.1f}"


def _plain_lines(label: str) -> list[str]:
    s = re.sub(r"<br\s*/?>", "\n", label or "", flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).split("\n")


def _style_num(style: str, key: str, default: float) -> float:
    m = re.search(rf"(?:^|;){key}=([0-9.]+)", style or "")
    return float(m.group(1)) if m else default


def word_count(label: str) -> int:
    """Words in a label once HTML tags and entities are stripped."""
    return len(" ".join(_plain_lines(label)).split())


def text_height(label: str, width: float, size: float = 12, pad: float = 20) -> float:
    """Estimated height a label needs at a given width (about 0.55 em per character)."""
    char_w = size * 0.55
    usable = max(width - pad, char_w)
    lines = 0
    for line in _plain_lines(label):
        lines += max(1, -(-int(len(line) * char_w) // int(usable)))
    return lines * size * 1.3 + pad


class Page:
    """One page (a <diagram>) of the file."""

    def __init__(self, diagram: ET.Element):
        self.diagram = diagram
        self.root = diagram.find("mxGraphModel/root")

    @property
    def name(self) -> str:
        return self.diagram.get("name", "")

    # ------------------------------------------------------------------ lookup
    def cells(self) -> list[ET.Element]:
        return self.root.findall("mxCell")

    def get(self, cid: str) -> ET.Element | None:
        for c in self.cells():
            if c.get("id") == cid:
                return c
        return None

    def set_label(self, cid: str, label: str) -> None:
        c = self.get(cid)
        if c is None:
            raise KeyError(f"{self.name}: no cell {cid}")
        c.set("value", label)

    def section(self, prefix: str) -> list[ET.Element]:
        p = prefix if prefix.endswith("_") else prefix + "_"
        return [c for c in self.cells() if (c.get("id") or "").startswith(p) or c.get("id") == p[:-1]]

    def bottom(self, prefix: str | None = None) -> float:
        """Lowest y of top-level shapes (optionally only one section). 0 on an empty page."""
        best = 0.0
        for c in self.section(prefix) if prefix else self.cells():
            g = c.find("mxGeometry")
            if g is None or c.get("parent") != "1":
                continue
            if c.get("vertex") == "1" and g.get("y") is not None:
                best = max(best, float(g.get("y")) + float(g.get("height", 0)))
            for p in g.iter("mxPoint"):
                if p.get("y") is not None and p.get("as") is None:
                    best = max(best, float(p.get("y")))
        return best

    # ------------------------------------------------------------------ editing
    def remove(self, prefix: str) -> int:
        """Delete every cell of a section, plus any cell parented to one of them."""
        gone = {c.get("id") for c in self.section(prefix)}
        changed = True
        while changed:
            changed = False
            for c in self.cells():
                if c.get("id") not in gone and c.get("parent") in gone:
                    gone.add(c.get("id"))
                    changed = True
        for c in self.cells():
            if c.get("id") in gone:
                self.root.remove(c)
        return len(gone)

    def shift(self, prefix: str, dy: float, dx: float = 0) -> int:
        """Move a section by dy (and dx). Children of containers move with their parent."""
        n = 0
        for c in self.section(prefix):
            if c.get("parent") != "1":
                continue
            g = c.find("mxGeometry")
            if g is None:
                continue
            if c.get("vertex") == "1":
                g.set("y", _fmt(float(g.get("y", 0)) + dy))
                g.set("x", _fmt(float(g.get("x", 0)) + dx))
            for p in g.iter("mxPoint"):
                if p.get("y") is not None:
                    p.set("y", _fmt(float(p.get("y")) + dy))
                if p.get("x") is not None:
                    p.set("x", _fmt(float(p.get("x")) + dx))
            n += 1
        return n

    def shift_below(self, y: float, dy: float, keep: Iterable[str] = ()) -> int:
        """Move every top-level shape whose top is at or below y (for inserting a section)."""
        keep_p = tuple(k if k.endswith("_") else k + "_" for k in keep)
        n = 0
        for c in self.cells():
            cid = c.get("id") or ""
            g = c.find("mxGeometry")
            if c.get("parent") != "1" or g is None or (keep_p and cid.startswith(keep_p)):
                continue
            if c.get("vertex") == "1" and float(g.get("y", 0)) >= y:
                g.set("y", _fmt(float(g.get("y")) + dy))
                n += 1
            for p in g.iter("mxPoint"):
                if p.get("y") is not None and float(p.get("y")) >= y:
                    p.set("y", _fmt(float(p.get("y")) + dy))
        return n

    # ------------------------------------------------------------------ primitives
    def vertex(self, cid: str, value: str, style: str, x: float, y: float, w: float, h: float, parent: str = "1") -> ET.Element:
        if self.get(cid) is not None:
            raise ValueError(f"{self.name}: duplicate id {cid}")
        c = ET.SubElement(self.root, "mxCell", id=cid, value=value, style=style, vertex="1", parent=parent)
        ET.SubElement(c, "mxGeometry", x=_fmt(x), y=_fmt(y), width=_fmt(w), height=_fmt(h), **{"as": "geometry"})
        return c

    def box(self, cid: str, label: str, x: float, y: float, w: float = 220, h: float | None = None,
            kind: str = "today", size: int = 12, extra: str = "", parent: str = "1") -> float:
        """A rounded box in a meaning colour. h=None sizes it to the text. Returns the height."""
        h = h or max(60.0, text_height(label, w, size))
        self.vertex(cid, label, BASE.format(size=size) + paint(kind) + extra, x, y, w, h, parent)
        return h

    def shape(self, cid: str, label: str, x: float, y: float, w: float | None = None, h: float | None = None,
              shape: str = "box", kind: str | None = None, size: int = 12, extra: str = "",
              parent: str = "1") -> ET.Element:
        """One shape from the vocabulary in SHAPES, in a meaning colour (default per shape)."""
        dw, dh = SHAPE_SIZE[shape]
        style = SHAPES[shape] + f"whiteSpace=wrap;html=1;fontSize={size};" + paint(kind or SHAPE_DEFAULT[shape]) + extra
        return self.vertex(cid, label, style, x, y, w or dw, h or dh, parent)

    def cylinder(self, cid: str, label: str, x: float, y: float, w: float = 160, h: float = 90,
                 kind: str = "today", **kw) -> ET.Element:
        """A database table or a set of rows."""
        return self.shape(cid, label, x, y, w, h, "cylinder", kind, **kw)

    def doc(self, cid: str, label: str, x: float, y: float, w: float = 160, h: float = 80,
            kind: str = "plain", **kw) -> ET.Element:
        """A context file (a page with a folded corner)."""
        return self.shape(cid, label, x, y, w, h, "doc", kind, **kw)

    def agent(self, cid: str, label: str, x: float, y: float, w: float = 150, h: float = 70,
              kind: str = "today", **kw) -> ET.Element:
        """An AI agent (hexagon)."""
        return self.shape(cid, label, x, y, w, h, "agent", kind, **kw)

    def person(self, cid: str, label: str, x: float, y: float, w: float = 30, h: float = 60,
               kind: str = "plain", **kw) -> ET.Element:
        """The user or another human (stick figure, label underneath)."""
        return self.shape(cid, label, x, y, w, h, "person", kind, **kw)

    def goal(self, cid: str, label: str, x: float, y: float, w: float = 200, h: float = 70,
             kind: str = "brand", **kw) -> ET.Element:
        """A goal or outcome (ellipse)."""
        return self.shape(cid, label, x, y, w, h, "goal", kind, **kw)

    def decision(self, cid: str, label: str, x: float, y: float, w: float = 160, h: float = 100,
                 kind: str = "plain", **kw) -> ET.Element:
        """A decision (rhombus); label its outgoing arrows yes / no."""
        return self.shape(cid, label, x, y, w, h, "decision", kind, **kw)

    def query(self, cid: str, label: str, x: float, y: float, w: float = 180, h: float = 80,
              kind: str = "lookup", **kw) -> ET.Element:
        """A query or filter (funnel: a flipped trapezoid)."""
        return self.shape(cid, label, x, y, w, h, "query", kind, **kw)

    def group(self, cid: str, label: str, x: float, y: float, w: float, h: float, kind: str = "plain",
              bars: int = 0, size: int = 13, extra: str = "", parent: str = "1") -> str:
        """A titled container. bars=N draws N small bars inside it, meaning "many of these".

        Give children parent=<cid> and coordinates relative to it. Pin arrows to its side
        (exit=(0.5, 1), entry=(0.5, 0)) so they do not cross its children."""
        self.vertex(cid, label, GROUP + f"fontSize={size};whiteSpace=wrap;html=1;" + paint(kind) + extra,
                    x, y, w, h, parent)
        for i in range(bars):
            self.vertex(f"{cid}_bar{i}", "", "rounded=1;html=1;" + paint("plain"), 16, 36 + i * 22, w - 32, 14, cid)
        return cid

    def rule(self, cid: str, label: str, x: float, y: float, w: float = 1400, h: float = 44,
             parent: str = "1") -> float:
        """The one-line rule bar at the bottom of an Explanations panel (brand blue, white bold text)."""
        self.vertex(cid, f"<b>{label}</b>", BASE.format(size=14) + paint("brand") + NO_CAP + "align=left;spacingLeft=14;",
                    x, y, w, h, parent)
        return h

    def text(self, cid: str, label: str, x: float, y: float, w: float = 1380, h: float | None = None,
             size: str | int = "body", color: str | None = None, extra: str = "") -> float:
        px = TEXT_SIZES.get(size, size) if isinstance(size, str) else size
        if color is None:
            color = G500 if size in ("sub", "note") else INK
        h = h or text_height(label, w, px, pad=8)
        style = TEXT.format(size=px) + f"fontColor={color};" + extra
        self.vertex(cid, label, style, x, y, w, h)
        return h

    def heading(self, cid: str, label: str, x: float, y: float, w: float = 1400, level: str = "head") -> float:
        return self.text(cid, f"<b>{label}</b>", x, y, w, size=level)

    def edge(self, cid: str, src: str, tgt: str, label: str = "", dashed: bool = False,
             exit: tuple[float, float] | None = None, entry: tuple[float, float] | None = None,
             points: Iterable[tuple[float, float]] | None = None, extra: str = "", parent: str = "1") -> ET.Element:
        """A connection between two shape ids. exit/entry are (x, y) fractions of the box side."""
        if self.get(cid) is not None:
            raise ValueError(f"{self.name}: duplicate id {cid}")
        style = EDGE + ("dashed=1;" if dashed else "")
        if exit:
            style += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry:
            style += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        c = ET.SubElement(self.root, "mxCell", id=cid, value=label, style=style + extra, edge="1",
                          parent=parent, source=src, target=tgt)
        g = ET.SubElement(c, "mxGeometry", relative="1", **{"as": "geometry"})
        if points:
            arr = ET.SubElement(g, "Array", **{"as": "points"})
            for px, py in points:
                ET.SubElement(arr, "mxPoint", x=_fmt(px), y=_fmt(py))
        return c

    # ------------------------------------------------------------------ composites
    def table(self, cid: str, title: str, rows: list[tuple[str, str]], x: float, y: float, w: float = 360,
              kind: str = "today", row_h: int = 20, head: int = 30) -> float:
        """A database table: title bar plus one row per field, each (origin, text). Returns the height.

        Row ids are <cid>_r<i>. Never draw an arrow from a row: lint flags it. Show links in a separate
        "How the tables link" section instead (modules/database.md)."""
        h = head + row_h * len(rows)
        self.vertex(cid, title, TABLE.format(head=head) + paint(kind), x, y, w, h)
        for i, (origin, label) in enumerate(rows):
            self.vertex(f"{cid}_r{i}", label, ROW + ROW_FILL[origin], 0, head + row_h * i, w, row_h, cid)
        return h

    def grid(self, gid: str, label: str, x: float, y: float, widths: list[float],
             rows: list[list[tuple[str, str]]], row_h: int = 26) -> float:
        """Example database rows as a cell grid; the first row is usually ("h", column). Returns the height."""
        self.vertex(f"{gid}_lbl", f"<b>{label}</b>", "text;html=1;align=left;verticalAlign=bottom;fontSize=13;",
                    x, y - 26, max(sum(widths), 300), 22)
        for ri, row in enumerate(rows):
            cx = x
            for ci, (kind, value) in enumerate(row):
                self.vertex(f"{gid}_{ri}_{ci}", value, CELL + GRID_FILL[kind], cx, y + ri * row_h, widths[ci], row_h)
                cx += widths[ci]
        return row_h * len(rows)

    def panel(self, cid: str, title: str, x: float, y: float, w: float, h: float) -> str:
        """A titled container. Give children parent=<cid> and coordinates relative to it."""
        self.vertex(cid, title, PANEL, x, y, w, h)
        return cid

    def legend(self, prefix: str, items: list[tuple[str, str]], x: float, y: float, w: float = 230) -> float:
        """A row of small colour chips: [(kind, label), ...]. Returns the height."""
        for i, (kind, label) in enumerate(items):
            self.box(f"{prefix}_leg{i}", label, x + i * (w + 20), y, w, 30, kind=kind, size=11)
        return 30

    def key(self, prefix: str, items: list[tuple[str, str]], x: float, y: float, gap: float = 24) -> float:
        """The legend chip row at the top of a page: small sample shapes, each with a few words.

        items = [(shape or kind, label), ...]; a shape name ("cylinder", "agent", ...) draws that
        shape in its default colour, "group" a small container with bars ("many of these"), "rule" a
        brand-blue chip, and a colour kind ("missing", "added", ...) a small box.
        Returns the height (56)."""
        cx = x
        for i, (what, label) in enumerate(items):
            cid = f"{prefix}_key{i}"
            if what == "person":
                self.shape(cid, "", cx, y, 22, 44, "person", size=11)
                self.text(f"{cid}t", label, cx + 28, y + 12, 90, 24, size=11)
                cx += 28 + 90 + gap
                continue
            w = max(96, 7 * len(label) + 30)
            if what == "group":
                self.group(cid, label, cx, y, w, 56, kind="today", bars=1, size=11)
            elif what == "rule":
                self.box(cid, label, cx, y + 6, w, 34, kind="brand", size=11)
            elif what in SHAPES:
                self.shape(cid, label, cx, y, w, 50 if what in ("cylinder", "decision") else 40, what, size=11)
            else:
                self.box(cid, label, cx, y + 6, w, 34, kind=what, size=11)
            cx += w + gap
        return 56

    def workflow(self, wid: str, title: str, trigger: tuple[str, str], steps: list[dict], x: float, y: float,
                 step_w: float = 240, gap: float = 50) -> float:
        """One workflow lane: trigger -> steps, each step with its reads, writes and status changes below it.

        trigger = (kind, label), kind "external" for n8n, cron, webhooks or another system.
        steps   = [{"label": str, "reads": [..], "writes": [..], "status": [..]}]; lists may be empty.
        Returns the lane height."""
        col = step_w + gap
        lane_w = col * (len(steps) + 1) + gap
        chip_h = {k: max((text_height("<br>".join(s.get(k, [])), step_w - 20, 11) for s in steps if s.get(k)), default=0)
                  for k in ("reads", "writes", "status")}
        step_h = max(text_height(s["label"], step_w, 12) for s in steps) if steps else 60
        step_h = max(step_h, text_height(trigger[1], step_w, 12), 60)
        lane_h = 36 + 30 + step_h + 30 + sum(h + 31 for h in chip_h.values() if h) + 20
        self.panel(wid, title, x, y, lane_w, lane_h)
        top = 36 + 30
        self.box(f"{wid}_trig", trigger[1], gap, top, step_w, step_h, kind=trigger[0], parent=wid)
        prev = f"{wid}_trig"
        for i, s in enumerate(steps, 1):
            sx = gap + col * i
            sid = f"{wid}_s{i}"
            self.box(sid, s["label"], sx, top, step_w, step_h, kind="plain", parent=wid,
                     extra="align=left;spacingLeft=10;spacingRight=6;")
            self.edge(f"{wid}_e{i}", prev, sid, parent=wid)
            prev = sid
            cy = top + step_h + 30
            for key, kind, lead in (("reads", "today", "reads"), ("writes", "new", "writes"), ("status", "added", "status")):
                if not chip_h[key]:
                    continue
                if s.get(key):
                    body = f"<b>{lead}</b><br>" + "<br>".join(s[key])
                    self.box(f"{wid}_s{i}_{key}", body, sx + 10, cy, step_w - 20, chip_h[key] + 15, kind=kind,
                             size=11, parent=wid, extra="align=left;verticalAlign=top;spacingLeft=8;" + NO_CAP)
                cy += chip_h[key] + 16 + 15
        return lane_h


class Diagram:
    """A whole .drawio file: an <mxfile> with one <diagram> per page."""

    def __init__(self, tree: ET.ElementTree):
        self.tree = tree
        self.mxfile = tree.getroot()

    @classmethod
    def load(cls, path: str) -> "Diagram":
        root = ET.parse(path).getroot()
        if root.tag == "mxGraphModel":  # single-page file: wrap it
            wrap = ET.Element("mxfile")
            d = ET.SubElement(wrap, "diagram", id="page-1", name="Page-1")
            d.append(root)
            root = wrap
        for d in root.findall("diagram"):
            if d.find("mxGraphModel") is None:
                raise ValueError(f"page {d.get('name')} is compressed; download it uncompressed (downloadLink)")
        return cls(ET.ElementTree(root))

    @classmethod
    def new(cls, pages: Iterable[str] = PAGES) -> "Diagram":
        d = cls(ET.ElementTree(ET.Element("mxfile")))
        for name in pages:
            d.page(name)
        return d

    def pages(self) -> list[Page]:
        return [Page(d) for d in self.mxfile.findall("diagram")]

    def page(self, name: str, create: bool = True) -> Page:
        for d in self.mxfile.findall("diagram"):
            if d.get("name") == name:
                return Page(d)
        if not create:
            raise KeyError(f"no page {name}")
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "page"
        d = ET.SubElement(self.mxfile, "diagram", id=slug, name=name)
        m = ET.SubElement(d, "mxGraphModel", dx="1600", dy="1200", grid="1", gridSize="10", page="0")
        r = ET.SubElement(m, "root")
        ET.SubElement(r, "mxCell", id="0")
        ET.SubElement(r, "mxCell", id="1", parent="0")
        return Page(d)

    def save(self, path: str) -> None:
        ET.indent(self.tree, space=" ")
        self.tree.write(path, encoding="utf-8", xml_declaration=False)

    def excerpt(self, page: str, prefixes: Iterable[str]) -> "Diagram":
        """A one-page copy holding only the given sections (and their children), for rendering one part.

        Edges whose other end lies outside the sections are left out."""
        src = self.page(page, create=False)
        keep: set[str] = set()
        for pre in prefixes:
            keep |= {c.get("id") for c in src.section(pre)}
        if not keep:
            raise KeyError(f"{page}: no cells with prefix {', '.join(prefixes)}")
        keep = _related({c.get("id"): c for c in src.cells()}, keep) - {"0", "1"}
        out = Diagram.new([page])
        root = out.page(page).root
        for c in src.cells():
            if c.get("id") not in keep:
                continue
            if c.get("edge") == "1" and not {c.get("source"), c.get("target")} <= keep:
                continue
            root.append(copy.deepcopy(c))
        return out

    # ------------------------------------------------------------------ checks
    def lint(self) -> list[str]:
        """Problems the upload would warn about, caught before uploading."""
        issues: list[str] = []
        names = [p.name for p in self.pages()]
        for n in {n for n in names if names.count(n) > 1}:
            issues.append(f"duplicate page name: {n}")
        for p in self.pages():
            cells = p.cells()
            ids = [c.get("id") for c in cells]
            idset = set(ids)
            for cid in {i for i in ids if ids.count(i) > 1}:
                issues.append(f"{p.name}: duplicate id {cid}")
            styles = {c.get("id"): c.get("style") or "" for c in cells}
            containers = {i for i, s in styles.items()
                          if "container=1" in s or ("swimlane" in s and "childLayout=stackLayout" not in s)}
            titles = [html.unescape(re.sub(r"<[^>]+>", "", c.get("value") or "")).strip()
                      for c in cells if c.get("id") in containers and "swimlane" in styles[c.get("id")]]
            for t in {t for t in titles if t and titles.count(t) > 1}:
                issues.append(f"{p.name}: two sections titled '{t}'; part titles must be unique for doc embeds")
            for c in cells:
                cid = c.get("id")
                if cid not in ("0",) and c.get("parent") not in idset:
                    issues.append(f"{p.name}: {cid} has missing parent {c.get('parent')}")
                if c.get("edge") == "1":
                    for k in ("source", "target"):
                        if c.get(k) and c.get(k) not in idset:
                            issues.append(f"{p.name}: edge {cid} {k} {c.get(k)} does not exist")
                    style = c.get("style") or ""
                    if c.get("source") in containers and "exitX=" not in style:
                        issues.append(f"{p.name}: edge {cid} leaves container {c.get('source')} unpinned; "
                                      "set exit=(x, y) on its side so it does not cross the children")
                    if c.get("target") in containers and "entryX=" not in style:
                        issues.append(f"{p.name}: edge {cid} enters container {c.get('target')} unpinned; "
                                      "set entry=(x, y) on its side so it does not cross the children")
                if c.get("vertex") == "1":
                    g = c.find("mxGeometry")
                    style = c.get("style") or ""
                    if g is None or "swimlane" in style or "overflow=hidden" in style:
                        continue
                    n = word_count(c.get("value") or "")
                    if n > WORD_CAP and not style.startswith("text;") and NO_CAP not in style:
                        issues.append(f"{p.name}: {cid} has {n} words (cap {WORD_CAP}); "
                                      "show it with shapes and move the explanation to the doc")
                    if not n or "verticalLabelPosition=bottom" in style:  # empty, or label under the shape
                        continue
                    w, h = float(g.get("width", 0)), float(g.get("height", 0))
                    need = text_height(c.get("value") or "", w, _style_num(style, "fontSize", 12),
                                       pad=4 if style.startswith("text;") else 8)
                    if need > h * 1.15 + 4:
                        issues.append(f"{p.name}: text likely overflows {cid} (needs ~{int(need)}px, has {int(h)})")
            issues += self._overlaps(p)
            issues += self._routes(p)
        return issues

    # ------------------------------------------------------------------ route checks
    @staticmethod
    def _routes(p: Page) -> list[str]:
        """Arrows from table rows, edges drawn on top of each other, edges hugging a box side."""
        cells = {c.get("id"): c for c in p.cells()}
        rects = {cid: r for cid in cells if (r := _abs_rect(cells, cid)) is not None}
        out: list[str] = []
        segs: dict[str, list[Seg]] = {}
        ends: dict[str, set[str]] = {}
        for cid, c in cells.items():
            if c.get("edge") != "1":
                continue
            for k in ("source", "target"):
                end = c.get(k) or ""
                par = cells.get(cells[end].get("parent")) if end in cells else None
                if re.search(r"_r\d+$", end) and par is not None and "swimlane" in (par.get("style") or ""):
                    out.append(f"{p.name}: edge {cid} {k} is table row {end}; show the link as bold "
                               f"\"→ table\" text and draw it in the \"How the tables link\" section")
            segs[cid] = _edge_segments(cells, rects, c)
            ends[cid] = _related(cells, {c.get("source") or "", c.get("target") or ""})
        ids = sorted(segs)
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                shared = max((_collinear_overlap(s, t) for s in segs[a] for t in segs[b]), default=0)
                if shared > OVERLAP_MIN:
                    out.append(f"{p.name}: edges {a} and {b} run on top of each other for ~{int(shared)}px; "
                               f"give them separate lanes or exit/entry points")
        boxes = {cid: r for cid, r in rects.items() if _visible_box(cells[cid])}
        for cid in ids:
            for bid, r in boxes.items():
                if bid in ends[cid]:
                    continue
                run = max((_along_border(s, r) for s in segs[cid]), default=0)
                if run > BORDER_MIN:
                    out.append(f"{p.name}: edge {cid} runs along the side of {bid} for ~{int(run)}px; "
                               f"route it through the gap with points")
        return out

    @staticmethod
    def _overlaps(p: Page) -> list[str]:
        boxes: dict[str, list[tuple[str, float, float, float, float]]] = {}
        for c in p.cells():
            g = c.find("mxGeometry")
            if c.get("vertex") != "1" or g is None:
                continue
            x, y = float(g.get("x", 0)), float(g.get("y", 0))
            w, h = float(g.get("width", 0)), float(g.get("height", 0))
            boxes.setdefault(c.get("parent"), []).append((c.get("id"), x, y, x + w, y + h))
        out = []
        for group in boxes.values():
            group.sort(key=lambda b: b[2])
            for i, a in enumerate(group):
                for b in group[i + 1:]:
                    if b[2] >= a[4]:
                        break
                    ix = min(a[3], b[3]) - max(a[1], b[1])
                    iy = min(a[4], b[4]) - max(a[2], b[2])
                    if ix > 2 and iy > 2:
                        out.append(f"{p.name}: {a[0]} overlaps {b[0]}")
        return out


# ---------------------------------------------------------------------- route geometry
def _offset(cells: dict[str, ET.Element], parent: str | None) -> tuple[float, float]:
    """Absolute origin of a container (children's coordinates are relative to it)."""
    ox = oy = 0.0
    while parent and parent not in ("0", "1") and parent in cells:
        g = cells[parent].find("mxGeometry")
        if g is None:
            break
        ox += float(g.get("x", 0))
        oy += float(g.get("y", 0))
        parent = cells[parent].get("parent")
    return ox, oy


def _abs_rect(cells: dict[str, ET.Element], cid: str) -> Rect | None:
    c = cells.get(cid)
    g = c.find("mxGeometry") if c is not None else None
    if c is None or c.get("vertex") != "1" or g is None:
        return None
    ox, oy = _offset(cells, c.get("parent"))
    x, y = ox + float(g.get("x", 0)), oy + float(g.get("y", 0))
    return x, y, x + float(g.get("width", 0)), y + float(g.get("height", 0))


def _related(cells: dict[str, ET.Element], ids: set[str]) -> set[str]:
    """The given ids plus their ancestors and descendants (a table and its rows, a panel and its boxes)."""
    out = set(ids)
    for cid in ids:
        par = cells[cid].get("parent") if cid in cells else None
        while par and par in cells:
            out.add(par)
            par = cells[par].get("parent")
    changed = True
    while changed:
        changed = False
        for cid, c in cells.items():
            if cid not in out and c.get("parent") in out and c.get("parent") not in ("0", "1"):
                out.add(cid)
                changed = True
    return out


def _visible_box(c: ET.Element) -> bool:
    style = c.get("style") or ""
    return c.get("vertex") == "1" and not style.startswith("text;") and "strokeColor=none" not in style


def _style_frac(style: str, key: str) -> float | None:
    m = re.search(rf"(?:^|;){key}=(-?[0-9.]+)", style)
    return float(m.group(1)) if m else None


def _fixed_point(style: str, side: str, r: Rect | None) -> tuple[float, float] | None:
    fx, fy = _style_frac(style, f"{side}X"), _style_frac(style, f"{side}Y")
    if r is None or fx is None or fy is None:
        return None
    return r[0] + fx * (r[2] - r[0]), r[1] + fy * (r[3] - r[1])


def _to_box(pt: tuple[float, float], r: Rect) -> Seg | None:
    """Straight segment from a point to a box side when the box lies square to it; None when ambiguous."""
    x, y = pt
    if r[0] < x < r[2] and not r[1] <= y <= r[3]:
        return (x, y, x, r[1] if y < r[1] else r[3])
    if r[1] < y < r[3] and not r[0] <= x <= r[2]:
        return (x, y, r[0] if x < r[0] else r[2], y)
    return None


def _box_to_box(a: Rect, b: Rect) -> Seg | None:
    """Straight segment between two free boxes that face each other; None when the route bends."""
    lo, hi = max(a[0], b[0]), min(a[2], b[2])
    if hi - lo > 1:
        x = (lo + hi) / 2
        return (x, a[3], x, b[1]) if a[3] <= b[1] else (x, a[1], x, b[3]) if b[3] <= a[1] else None
    lo, hi = max(a[1], b[1]), min(a[3], b[3])
    if hi - lo > 1:
        y = (lo + hi) / 2
        return (a[2], y, b[0], y) if a[2] <= b[0] else (a[0], y, b[2], y) if b[2] <= a[0] else None
    return None


def _edge_segments(cells: dict[str, ET.Element], rects: dict[str, Rect], c: ET.Element) -> list[Seg]:
    """The axis-aligned parts of an edge's route that can be computed without draw.io's router.

    Uses source and target geometry, exitX/Y and entryX/Y, and the bend points. A part whose shape
    depends on the router (two free ends that do not face each other, or a diagonal between two
    fixed points) is left out rather than guessed."""
    style = c.get("style") or ""
    src, tgt = rects.get(c.get("source") or ""), rects.get(c.get("target") or "")
    ox, oy = _offset(cells, c.get("parent"))
    pts = [(ox + float(m.get("x", 0)), oy + float(m.get("y", 0)))
           for m in c.findall("mxGeometry/Array/mxPoint")]
    start, end = _fixed_point(style, "exit", src), _fixed_point(style, "entry", tgt)
    raw: list[Seg | None] = []
    chain = ([start] if start else []) + pts + ([end] if end else [])
    if not chain:
        raw.append(_box_to_box(src, tgt) if src and tgt else None)
    else:
        if not start and src:
            s = _to_box(chain[0], src)
            raw.append((s[2], s[3], s[0], s[1]) if s else None)
        raw += [(a[0], a[1], b[0], b[1]) for a, b in zip(chain, chain[1:])]
        if not end and tgt:
            raw.append(_to_box(chain[-1], tgt))
    return [s for s in raw if s and (abs(s[0] - s[2]) < 0.5 or abs(s[1] - s[3]) < 0.5)]


def _collinear_overlap(a: Seg, b: Seg) -> float:
    """Shared length of two segments on the same horizontal or vertical line."""
    ah, bh = abs(a[1] - a[3]) < 0.5, abs(b[1] - b[3]) < 0.5
    av, bv = abs(a[0] - a[2]) < 0.5, abs(b[0] - b[2]) < 0.5
    if ah and bh and not (av or bv) and abs(a[1] - b[1]) <= SAME_LINE:
        return min(max(a[0], a[2]), max(b[0], b[2])) - max(min(a[0], a[2]), min(b[0], b[2]))
    if av and bv and not (ah or bh) and abs(a[0] - b[0]) <= SAME_LINE:
        return min(max(a[1], a[3]), max(b[1], b[3])) - max(min(a[1], a[3]), min(b[1], b[3]))
    return 0.0


def _along_border(s: Seg, r: Rect) -> float:
    """Length of a segment that runs within BORDER_GAP of one side of a box."""
    if abs(s[1] - s[3]) < 0.5 and abs(s[0] - s[2]) >= 0.5:
        if min(abs(s[1] - r[1]), abs(s[1] - r[3])) <= BORDER_GAP:
            return min(max(s[0], s[2]), r[2]) - max(min(s[0], s[2]), r[0])
    elif abs(s[0] - s[2]) < 0.5 and abs(s[1] - s[3]) >= 0.5:
        if min(abs(s[0] - r[0]), abs(s[0] - r[2])) <= BORDER_GAP:
            return min(max(s[1], s[3]), r[3]) - max(min(s[1], s[3]), r[1])
    return 0.0


# ---------------------------------------------------------------------- CLI
def _main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("new"); s.add_argument("out"); s.add_argument("--pages", default=",".join(PAGES))
    s = sub.add_parser("info"); s.add_argument("file")
    s = sub.add_parser("lint"); s.add_argument("file")
    for name in ("shift", "remove"):
        s = sub.add_parser(name); s.add_argument("file"); s.add_argument("page"); s.add_argument("prefix")
        if name == "shift":
            s.add_argument("dy", type=float)
        s.add_argument("-o", "--out")
    s = sub.add_parser("excerpt"); s.add_argument("file"); s.add_argument("page"); s.add_argument("prefixes")
    s.add_argument("out")
    a = ap.parse_args(argv)

    if a.cmd == "new":
        Diagram.new([p.strip() for p in a.pages.split(",") if p.strip()]).save(a.out)
        print(f"wrote {a.out}")
        return 0
    d = Diagram.load(a.file)
    if a.cmd == "excerpt":
        try:
            ex = d.excerpt(a.page, [x.strip() for x in a.prefixes.split(",") if x.strip()])
        except KeyError as e:
            print(f"excerpt: {e.args[0]}", file=sys.stderr)
            return 1
        ex.save(a.out)
        print(f"wrote {a.out}")
        return 0
    if a.cmd == "info":
        for p in d.pages():
            prefixes: dict[str, int] = {}
            for c in p.cells():
                cid = c.get("id") or ""
                if "_" in cid:
                    prefixes[cid.split("_")[0]] = prefixes.get(cid.split("_")[0], 0) + 1
            print(f"{p.name}: {len(p.cells()) - 2} cells, bottom y={int(p.bottom())}")
            for pre, n in sorted(prefixes.items(), key=lambda kv: p.bottom(kv[0])):
                print(f"  {pre}_  {n} cells, bottom y={int(p.bottom(pre))}")
        return 0
    if a.cmd == "lint":
        issues = d.lint()
        for i in issues:
            print(i)
        print("clean" if not issues else f"{len(issues)} issue(s)")
        return 1 if issues else 0
    page = d.page(a.page, create=False)
    n = page.shift(a.prefix, a.dy) if a.cmd == "shift" else page.remove(a.prefix)
    d.save(a.out or a.file)
    print(f"{a.cmd}: {n} cells in {a.page}/{a.prefix}_")
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
