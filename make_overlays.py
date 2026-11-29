"""Overlay the generated values on Figure 4 of the article PDF.

Left: the figure as published. Right: the same crop with
  - a red ring around every plotted square that replay.py reproduces (both coordinates),
  - a black + at the generated value, drawn at the page position the figure's own tick marks give,
  - a grey ring around every extracted square that is not reproduced (none, if all match).
Writes overlays/figure_4_overlay.png. Needs PyMuPDF, NumPy and matplotlib; run extract_figure_points.py
and replay.py first (it reads points.csv, axes.csv and compare.csv).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1155--2022--8332180.pdf"
XCOL = "Sampling ratio value"
YCOL = "Numerical distribution of landscape image sequence"
TOL = 1.4e-4  # axis units, as in replay.py
ZOOM = 6  # pixels per pt
OUT = HERE / "overlays"


def main():
    OUT.mkdir(exist_ok=True)
    pts = [r for r in csv.DictReader(open(HERE / "points.csv", encoding="utf-8")) if r["figure"] == "Figure 4"]
    cmp_ = {r["point"]: r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
    ax_ = [r for r in csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")) if r["figure"] == "Figure 4"]
    # value -> page position (pt), from the tick marks of the figure itself
    to_pt = {}
    for axis in ("x", "y"):
        t = [(float(r["tick_label"]), float(r["tick_pt"])) for r in ax_ if r["axis"] == axis]
        b, a = np.polyfit([v for v, _ in t], [p for _, p in t], 1)
        to_pt[axis] = (a, b)
    rows = []
    for r in pts:
        c = cmp_[r["point"]]
        dx = float(c[f"{XCOL}_diff"])
        dy = float(c[f"{YCOL}_diff"])
        gx = float(c[f"{XCOL}_generated"])
        gy = float(c[f"{YCOL}_generated"])
        rows.append({"x": float(r["x_pt"]), "y": float(r["y_pt"]),
                     "gx": to_pt["x"][0] + to_pt["x"][1] * gx, "gy": to_pt["y"][0] + to_pt["y"][1] * gy,
                     "ok": abs(dx) <= TOL and abs(dy) <= TOL, "d": max(abs(dx), abs(dy))})
    ok = [r for r in rows if r["ok"]]
    other = [r for r in rows if not r["ok"]]

    doc = fitz.open(PDF)
    page = doc[5]
    clip = fitz.Rect(50, 62, 310, 246)  # the plot, its axis titles and the colour bar
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    w_in = 6.0
    h_in = w_in * clip.height / clip.width + 0.9
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=200)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 4 as published", fontsize=11)
    axes[1].set_title(f"Figure 4: {len(ok)} of {len(rows)} squares reproduced by NumPy seed 42, uniform(-1, 1)",
                      fontsize=10)
    ax = axes[1]
    if other:
        ax.scatter([r["x"] for r in other], [r["y"] for r in other], s=62, facecolors="none",
                   edgecolors="0.55", linewidths=0.4)
    ax.scatter([r["x"] for r in ok], [r["y"] for r in ok], s=62, facecolors="none", edgecolors="#d62728",
               linewidths=0.6)
    ax.scatter([r["gx"] for r in ok], [r["gy"] for r in ok], s=14, marker="+", color="black", linewidths=0.4)
    ax.annotate("x: draws 0-799, y: draws 800-1599\n-1 + 2 u  (u = seed 42 draw)", (clip.x0 + 2, clip.y1 - 1),
                ha="left", va="bottom", fontsize=6, color="#d62728",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#d62728", lw=0.4, alpha=0.95))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published square, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published square, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    worst = max(r["d"] for r in ok)
    fig.text(0.5, 0.045, f"largest |published - generated| in this figure: {worst:.1e} axis units "
             f"(figure axes run -1 to 1)", ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_4_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
