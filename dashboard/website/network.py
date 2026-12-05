"""Apriori rules as a directed hypergraph for Dash Cytoscape.

Each rule is its own node: antecedent items connect into it, one arrow leaves it for the consequent.
A rule {A, B} -> C therefore never appears as separate A -> C and B -> C links.
"""
import math

import numpy as np

from dashboard.website import data
from dashboard.website.theme import COND, CREAM, INK, MUSTARD, PAPER, RED

FIELDS = ["Crime", "Time", "Location", "Arrest", "Domestic", "Day"]
# Paper colour of each evidence card, by transaction field.
FIELD_COLORS = {"Crime": "#F9D77E", "Location": "#A9D9D2", "Time": PAPER, "Day": CREAM, "Arrest": "#F4A99D", "Domestic": "#F8C9A0"}
RX, RY = 540, 350


def split(itemset):
    return itemset.split(" + ")


def _item_positions(items):
    ordered = sorted(items, key=lambda i: (FIELDS.index(i.split("=")[0]), i))
    slots, prev = [], None
    for item in ordered:
        field = item.split("=")[0]
        if prev is not None and field != prev:
            slots.append(None)
        slots.append(item)
        prev = field
    slots.append(None)
    step = 2 * math.pi / len(slots)
    pos = {}
    for k, item in enumerate(slots):
        if item:
            a = math.pi + k * step  # start on the left, run clockwise
            pos[item] = (RX * math.cos(a), RY * math.sin(a))
    return pos


def _rule_positions(table, pos):
    pts = []
    for r in table.itertuples():
        ante = np.mean([pos[i] for i in split(r.antecedent)], axis=0)
        cons = np.array(pos[r.consequent])
        pts.append(0.62 * (0.42 * ante + 0.58 * cons))
    pts = np.array(pts, dtype=float)
    for _ in range(80):  # light repulsion so rules on the same item set stay clickable
        moved = False
        for i in range(len(pts)):
            d = pts[i] - pts
            dist = np.hypot(d[:, 0], d[:, 1])
            close = (dist < 30) & (dist > 0)
            if close.any():
                pts[i] += (d[close] / dist[close, None]).sum(axis=0) * 6
                moved = True
            same = (dist == 0)
            same[i] = False
            if same.any():
                pts[i] += np.array([7.0, 5.0]) * (i % 3 - 1 or 1)
                moved = True
        if not moved:
            break
    return pts


def all_items():
    items = set()
    for r in data.rules().itertuples():
        items.update(split(r.antecedent))
        items.add(r.consequent)
    return items


def build_elements(table, focus=None):
    """table: filtered rules. focus: a rule_id or an item to emphasise (others fade)."""
    rules = data.rules()
    pos = _item_positions(all_items())
    rule_pts = dict(zip(rules.rule_id, _rule_positions(rules, pos)))
    support1 = data.itemsets().query("length == 1").set_index("itemset")["support"]

    visible_items = set()
    for r in table.itertuples():
        visible_items.update(split(r.antecedent))
        visible_items.add(r.consequent)

    related = None
    if focus:
        if focus.startswith("R") and focus in set(table.rule_id):
            row = table.set_index("rule_id").loc[focus]
            related = {focus, row.consequent, *split(row.antecedent)}
        elif focus in visible_items:
            ids = table[table.antecedent.str.split(" \\+ ").map(lambda s: focus in s) | (table.consequent == focus)]
            related = {focus, *ids.rule_id}
            for r in ids.itertuples():
                related.update(split(r.antecedent)); related.add(r.consequent)

    def cls(base, key):
        if related is None:
            return base
        return f"{base} {'focus' if key in related else 'faded'}"

    elements = []
    for item in sorted(visible_items):
        field, value = item.split("=", 1)
        x, y = pos[item]
        label = f"{field} · {value}" if field in ("Arrest", "Domestic") else value
        elements.append({"data": {"id": item, "label": label, "w": 6.4 * len(label) + 4,
                                  "field": field, "kind": "item", "support": float(support1.get(item, np.nan))},
                         "position": {"x": x, "y": y}, "classes": cls(f"item {field.lower()}", item)})
    for r in table.itertuples():
        x, y = rule_pts[r.rule_id]
        elements.append({"data": {"id": r.rule_id, "label": r.rule_id, "kind": "rule", "lift": float(r.lift),
                                  "support": float(r.support), "persistent": bool(r.persistent)},
                         "position": {"x": float(x), "y": float(y)},
                         "classes": cls("rule" + ("" if r.persistent else " lapsed"), r.rule_id)})
        for a in split(r.antecedent):
            elements.append({"data": {"id": f"{a}>{r.rule_id}", "source": a, "target": r.rule_id},
                             "classes": cls("ante", r.rule_id)})
        elements.append({"data": {"id": f"{r.rule_id}>{r.consequent}", "source": r.rule_id, "target": r.consequent},
                         "classes": cls("cons", r.rule_id)})
    return elements


STYLESHEET = [
    {"selector": "node.item", "style": {
        "shape": "rectangle", "label": "data(label)", "width": "data(w)", "height": 24, "padding": "8px",
        "background-color": PAPER, "border-width": 2, "border-color": INK, "color": INK,
        "font-family": COND, "font-size": 12, "font-weight": 700, "text-valign": "center", "text-halign": "center",
        "text-transform": "uppercase", "transition-property": "opacity, border-color", "transition-duration": "250ms"}},
    *[{"selector": f"node.{f.lower()}", "style": {"background-color": c}} for f, c in FIELD_COLORS.items()],
    {"selector": "node.rule", "style": {
        "shape": "ellipse", "width": "mapData(support, 0.01, 0.1, 13, 30)", "height": "mapData(support, 0.01, 0.1, 13, 30)",
        "background-color": "mapData(lift, 1.2, 9.5, #F17B65, #8E2420)", "border-width": 2, "border-color": INK,
        "label": "", "transition-property": "opacity", "transition-duration": "250ms"}},
    {"selector": "node.rule.lapsed", "style": {"border-width": 2, "border-color": INK, "border-style": "dashed",
                                               "background-color": PAPER}},
    {"selector": "edge.ante", "style": {"width": 2, "line-color": RED, "curve-style": "straight", "opacity": 0.85,
                                        "transition-property": "opacity", "transition-duration": "250ms"}},
    {"selector": "edge.cons", "style": {"width": 2.4, "line-color": INK, "curve-style": "straight",
                                        "target-arrow-shape": "triangle", "target-arrow-color": INK,
                                        "arrow-scale": 1, "transition-property": "opacity",
                                        "transition-duration": "250ms"}},
    {"selector": ".faded", "style": {"opacity": 0.12}},
    {"selector": "node.rule.focus", "style": {"border-width": 3, "border-color": INK, "label": "data(label)",
                                              "color": INK, "font-family": COND, "font-size": 13, "font-weight": 800,
                                              "text-margin-y": -14, "text-background-color": PAPER,
                                              "text-background-opacity": 1, "text-background-padding": "2px"}},
    {"selector": "node:selected", "style": {"border-width": 3, "border-color": MUSTARD}},
]


def interpret(r, cutoff):
    lhs = " and ".join(split(r.antecedent))
    held = "met all three thresholds again" if r.persistent else "fell below at least one threshold"
    return (f"In the discovery period, {r.confidence:.0%} of records with {lhs} also had {r.consequent}. "
            f"That is {r.lift:.1f}× the overall rate of {r.consequent}. "
            f"From {cutoff} onward the rule {held} (confidence {r.later_confidence:.0%}, lift {r.later_lift:.1f}). "
            "This is co-occurrence within single records, not a cause or a prediction for any individual case.")
