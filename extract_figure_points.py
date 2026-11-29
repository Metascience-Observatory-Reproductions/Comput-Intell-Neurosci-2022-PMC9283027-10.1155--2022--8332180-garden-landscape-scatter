"""Read the plotted points of Figures 1, 4, 5 and 8 out of the article PDF and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as sources/10.1155--2022--8332180.pdf
(open access, not redistributed with this repository). Writes

  axes.csv      the tick marks of each panel (PDF coordinate in pt, tick label)
  points.csv    one row per plotted mark: figure, series, point number (in drawing order),
                PDF x and y (pt), x and y in axis units, fill colour
  Comput-Intell-Neurosci-2022-PMC9283027-10.1155--2022--8332180-garden-landscape-scatter.csv
                the Figure 4 scatter alone (800 squares): x and y in axis units, drawing order

Calibration: value = a + b * pt, a least-squares line through the tick marks (the largest tick
residual is printed). A mark's position is the centre of its bounding box (squares, circles) or
the vertex of its polyline (Figure 8), or the free end of its bar (Figure 5).
Run:  python extract_figure_points.py
"""
import csv
import re
import sys
from pathlib import Path

import fitz
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1155--2022--8332180.pdf"
NAME = "Comput-Intell-Neurosci-2022-PMC9283027-10.1155--2022--8332180-garden-landscape-scatter"


def drawings(page):
    return [d for d in page.get_drawings(extended=True) if d.get("type") not in ("clip", "group")]


def ops(d):
    return [it[0] for it in d["items"]]


def ticks_x(dr, y_lo, y_hi, x_lo, x_hi):
    """Vertical tick marks (zero-width line, 1-4 pt tall) inside a box: list of (x, bottom y)."""
    return sorted((d["rect"].x0, d["rect"].y1) for d in dr if d["type"] == "s" and ops(d) == ["l"]
                  and d["rect"].width == 0 and 0.5 < d["rect"].height < 4
                  and y_lo < d["rect"].y0 < y_hi and x_lo < d["rect"].x0 < x_hi)


def ticks_y(dr, x_lo, x_hi, y_lo, y_hi):
    """Horizontal tick marks (zero-height line, 1-4 pt wide) inside a box: list of (y, left x)."""
    return sorted((d["rect"].y0, d["rect"].x0) for d in dr if d["type"] == "s" and ops(d) == ["l"]
                  and d["rect"].height == 0 and 0.5 < d["rect"].width < 4
                  and x_lo < d["rect"].x0 < x_hi and y_lo < d["rect"].y0 < y_hi)


def label_of(words, tick, axis):
    """Numeric label of a tick: below an x tick, left of a y tick (minus signs normalised)."""
    pos, other = tick
    for w in words:
        t = w[4].replace("\u2212", "-").replace("\u2013", "-")
        if not re.fullmatch(r"-?\d+(\.\d+)?", t):
            continue
        if axis == "x" and abs((w[0] + w[2]) / 2 - pos) < 2 and 0 <= w[1] - other < 8:
            return float(t)
        if axis == "y" and abs((w[1] + w[3]) / 2 - pos) < 3 and -1 < other - w[2] < 6:
            return float(t)
    return None


def calibrate(words, tk, axis, label):
    pairs = []
    for t in tk:
        lab = label_of(words, t, axis)
        if lab is not None:
            pairs.append((t[0], lab))
    pt = np.array([p for p, _ in pairs])
    v = np.array([q for _, q in pairs])
    b, a = np.polyfit(pt, v, 1)
    res = float(np.abs(a + b * pt - v).max())
    return (a, b), pairs, res


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    doc = fitz.open(str(PDF))
    pts, axes = [], []

    def add_axes(fig, panel, axis, pairs, fit, res):
        print(f"{fig} {panel} {axis} axis: {len(pairs)} ticks, value = {fit[0]:.5f} + {fit[1]:.7f} * pt, "
              f"largest tick residual {res:.5f}")
        for p, v in pairs:
            axes.append({"figure": fig, "panel": panel, "axis": axis, "tick_pt": f"{p:.3f}", "tick_label": f"{v:g}"})

    # ---- Figure 1 (page 4): two classes of round dots
    page = doc[3]
    dr, words = drawings(page), page.get_text("words")
    fx, px, rx = calibrate(words, ticks_x(dr, 355, 366, 80, 300), "x", "x")
    fy, py, ry = calibrate(words, ticks_y(dr, 80, 90, 205, 370), "y", "y")
    add_axes("Figure 1", "scatter", "x", px, fx, rx)
    add_axes("Figure 1", "scatter", "y", py, fy, ry)
    circles = [d for d in dr if d["type"] == "fs" and ops(d) == ["c"] * 8]
    cls = {}
    for d in circles:
        cls.setdefault(tuple(round(float(v), 2) for v in d["fill"]), []).append(d)
    # class A is the teal series (0, .69, .68), class B the red one, as in the legend
    for series, key in (("class A", (0.0, 0.69, 0.68)), ("class B", (0.93, 0.15, 0.25))):
        for i, d in enumerate(cls[key], 1):
            r = d["rect"]
            x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            pts.append({"figure": "Figure 1", "series": series, "point": i, "x_pt": x, "y_pt": y,
                        "x": fx[0] + fx[1] * x, "y": fy[0] + fy[1] * y, "fill": "%.2f/%.2f/%.2f" % key})

    # ---- Figure 4 (page 6): 800 coloured squares
    page = doc[5]
    dr, words = drawings(page), page.get_text("words")
    fx, px, rx = calibrate(words, ticks_x(dr, 218, 224, 95, 260), "x", "x")
    fy, py, ry = calibrate(words, ticks_y(dr, 92, 97, 75, 220), "y", "y")
    add_axes("Figure 4", "scatter", "x", px, fx, rx)
    add_axes("Figure 4", "scatter", "y", py, fy, ry)
    sq = [d for d in dr if d["type"] == "fs" and ops(d) == ["re"]]
    for i, d in enumerate(sq, 1):
        r = d["rect"]
        x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        pts.append({"figure": "Figure 4", "series": "squares", "point": i, "x_pt": x, "y_pt": y,
                    "x": fx[0] + fx[1] * x, "y": fy[0] + fy[1] * y,
                    "fill": "%.4f/%.4f/%.4f" % tuple(d["fill"])})

    # ---- Figure 5 (page 6): two bar panels (a: top, b: bottom); value at the free end of each bar
    bars = [d for d in dr if d["type"] == "f" and ops(d) == ["re"] and d["rect"].x0 > 340 and d["rect"].height > 0.02
            and d["rect"].width < 25 and d["fill"] is not None and abs(d["fill"][0] - 0.0) < 0.05]
    for panel, (ylo, yhi) in (("a", (70, 140)), ("b", (165, 235))):
        tk = ticks_y(dr, 345, 349, ylo, yhi)
        fit, pairs, res = calibrate(words, tk, "y", "y")
        add_axes("Figure 5", panel, "y", pairs, fit, res)
        zero = -fit[0] / fit[1]  # pt position of value 0
        bs = sorted([d for d in bars if ylo < d["rect"].y0 < yhi and ylo < d["rect"].y1 <= yhi + 1],
                    key=lambda d: d["rect"].x0)
        for i, d in enumerate(bs, 1):
            r = d["rect"]
            end = r.y0 if abs(r.y1 - zero) < abs(r.y0 - zero) else r.y1
            pts.append({"figure": "Figure 5", "series": panel, "point": i, "x_pt": (r.x0 + r.x1) / 2, "y_pt": end,
                        "x": i - 1, "y": fit[0] + fit[1] * end, "fill": ""})

    # ---- Figure 8 (page 8): two 100-vertex polylines (group a: top, group b: bottom)
    page = doc[7]
    dr, words = drawings(page), page.get_text("words")
    lines = sorted([d for d in dr if d["type"] == "s" and len(d["items"]) == 99], key=lambda d: d["rect"].y0)
    for (name, (ylo, yhi)), d in zip((("group a", (380, 450)), ("group b", (475, 545))), lines):
        tk = ticks_y(dr, 336, 342, ylo, yhi)
        fit, pairs, res = calibrate(words, tk, "y", "y")
        add_axes("Figure 8", name, "y", pairs, fit, res)
        verts = [d["items"][0][1]] + [it[2] for it in d["items"]]
        for i, p in enumerate(verts):
            pts.append({"figure": "Figure 8", "series": name, "point": i, "x_pt": p.x, "y_pt": p.y,
                        "x": i, "y": fit[0] + fit[1] * p.y, "fill": ""})

    cols = ["figure", "series", "point", "x_pt", "y_pt", "x", "y", "fill"]
    with open(HERE / "points.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for p in pts:
            w.writerow({k: (f"{p[k]:.6f}" if isinstance(p[k], float) else p[k]) for k in cols})
    with open(HERE / "axes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(axes[0]))
        w.writeheader()
        w.writerows(axes)
    f4 = [p for p in pts if p["figure"] == "Figure 4"]
    with open(HERE / f"{NAME}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["point", "Sampling ratio value", "Numerical distribution of landscape image sequence",
                    "x_pt", "y_pt", "fill_rgb"])
        for p in f4:
            w.writerow([p["point"], f"{p['x']:.6f}", f"{p['y']:.6f}", f"{p['x_pt']:.4f}", f"{p['y_pt']:.4f}", p["fill"]])
    from collections import Counter
    print("points per figure/series:", dict(Counter((p["figure"], p["series"]) for p in pts)))


if __name__ == "__main__":
    main()
