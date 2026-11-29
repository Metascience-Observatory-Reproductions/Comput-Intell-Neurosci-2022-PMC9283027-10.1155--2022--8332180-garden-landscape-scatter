"""Consistency checks for Figure 4 that need no detector. Run: python checks.py (needs numpy, scipy, matplotlib)."""
import csv
from pathlib import Path

import numpy as np
from matplotlib import colormaps
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
NAME = "Comput-Intell-Neurosci-2022-PMC9283027-10.1155--2022--8332180-garden-landscape-scatter"
pts = [r for r in csv.DictReader(open(HERE / "points.csv", encoding="utf-8")) if r["figure"] == "Figure 4"]
x = np.array([float(r["x"]) for r in pts])
y = np.array([float(r["y"]) for r in pts])
xpt = np.array([float(r["x_pt"]) for r in pts])
ypt = np.array([float(r["y_pt"]) for r in pts])
rgb = np.array([[float(v) for v in r["fill"].split("/")] for r in pts])
n = len(x)
u = np.random.RandomState(42).random_sample(4000)  # raw draws, stream positions 0-3999

print(f"1. Figure 4 has {n} squares; x in [{x.min():.4f}, {x.max():.4f}], y in [{y.min():.4f}, {y.max():.4f}]")

# 2. the map from raw draw to page position is a straight line with round constants
for nm, v, t in (("x", xpt, u[:n]), ("y", ypt, u[n:2 * n])):
    b, a = np.polyfit(t, v, 1)
    print(f"2. {nm}: page position (pt) = {a:.4f} + {b:.4f} * draw, largest residual "
          f"{np.abs(v - (a + b * t)).max():.4f} pt")
xa = np.polyfit(u[:n], x, 1)[::-1]
ya = np.polyfit(u[n:2 * n], y, 1)[::-1]
print(f"   in axis units: x = {xa[0]:.5f} + {xa[1]:.5f} * draw; y = {ya[0]:.5f} + {ya[1]:.5f} * draw "
      f"(that is uniform(-1, 1))")

# 3. chance level: how many seeds reproduce the first 5 plotted x values?
tol = 1.4e-4
hits = [s for s in range(20000)
        if np.abs(np.random.RandomState(s).uniform(-1, 1, 5) - x[:5]).max() < tol]
print(f"3. seeds 0-19999 whose first 5 uniform(-1, 1) draws equal the first 5 plotted x values "
      f"(tolerance {tol}): {hits}")

# 4. the same stream at other offsets does not give x or y
off = [o for o in range(0, 3000)
       if np.abs(-1 + 2 * u[o:o + n] - x).max() < tol and o != 0]
print(f"4. stream offsets 1-2999 (seed 42) at which the 800 draws also equal the plotted x values: {off}")

# 5. marker colour: monotone in draws 1600-2399 (a third block of the same stream), not at other offsets
lut = colormaps["viridis"](np.linspace(0, 1, 256))[:, :3]
level = ((rgb[:, None, :] - lut[None]) ** 2).sum(2).argmin(1)  # nearest viridis level of each fill
rho = {o: spearmanr(u[o:o + n], level)[0] for o in range(0, 3200)}
best = max(rho, key=lambda o: abs(rho[o]))
others = max(abs(v) for o, v in rho.items() if o != best)
print(f"5. Spearman correlation of the marker colour level with the raw draws: offset {best}: "
      f"{rho[best]:.5f}; largest |rho| at any other offset 0-3199: {others:.3f}")
print(f"   {len(set(map(tuple, rgb.round(4))))} distinct fill colours among {n} squares; the PDF's colours are "
      "not exactly viridis (a colour conversion), so colours are an ordering check only, not a reproduction")

# 6. drawing order: squares are listed in the order the PDF draws them; the match above holds in that order
print("6. the match above uses the PDF's drawing order, i.e. row i of the plotted data is (x[i], y[i])")
