"""Regenerate the 800 plotted points of Figure 4 and compare them with the values read from the PDF.

NumPy only. The published values are in <name>.csv (written by extract_figure_points.py from the
article PDF: the centre of each plotted square, converted to axis units with the figure's tick marks).
Writes compare.csv and exits non-zero unless every one of the 1600 coordinates is reproduced.

Tolerance: 0.01 pt of page space (the PDF stores coordinates in float32; the largest difference seen
is about 0.002 pt), i.e. 1.4e-4 axis units here (the axes run -1..1 over about 144 pt).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Comput-Intell-Neurosci-2022-PMC9283027-10.1155--2022--8332180-garden-landscape-scatter"
XCOL = "Sampling ratio value"
YCOL = "Numerical distribution of landscape image sequence"
TOL = 1.4e-4  # axis units (about 0.01 pt)
N = 800

rows = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
assert len(rows) == N, len(rows)

# the generating program: seed once, draw x, then y
rs = np.random.RandomState(42)
x_gen = rs.uniform(-1, 1, N)  # stream positions 0-799
y_gen = rs.uniform(-1, 1, N)  # stream positions 800-1599

out, bad, worst = [], 0, 0.0
for i, r in enumerate(rows):
    rec = {"point": r["point"]}
    for col, gen in ((XCOL, x_gen[i]), (YCOL, y_gen[i])):
        pub = float(r[col])
        d = pub - gen
        worst = max(worst, abs(d))
        bad += abs(d) > TOL
        rec[f"{col}_published"] = repr(pub)
        rec[f"{col}_generated"] = repr(float(gen))
        rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)

total = 2 * N
print(f"largest |published - generated| = {worst:.2e} axis units ({worst * 71.83:.4f} pt)")
print(f"{total - bad} of {total} plotted coordinates reproduced (tolerance {TOL:g} axis units = 0.01 pt)")
sys.exit(1 if bad else 0)
