"""Print the README's tables from compare.csv (run replay.py first): first and last rows, and the blocks-by-seed table."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
X = "Sampling ratio value"
Y = "Numerical distribution of landscape image sequence"

print("<table>")
print(f'<tr><th rowspan="2">square</th><th colspan="2">{X} (x)</th><th colspan="2">{Y} (y)</th></tr>')
print("<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>")
for r in rows[:5] + rows[-3:]:
    print(f"<tr><td>{r['point']}</td><td>{float(r[X + '_published']):.4f}</td><td>{float(r[X + '_generated']):.4f}</td>"
          f"<td>{float(r[Y + '_published']):.4f}</td><td>{float(r[Y + '_generated']):.4f}</td></tr>")
print("</table>")
n = len(rows)  # blocks by seed: one seed, two blocks (x then y)

print("\n| seed | generator | blocks | cells | draws used (0-based) | where |\n|---|---|---|---|---|---|")
print(f"| 42 | `numpy_legacy:uniform` (`np.random.seed(42); np.random.uniform(-1, 1)`) | 2 | {2 * n} | 0-{2 * n - 1} | "
      f"Figure 4, x and y of the {n} squares |")
print(f"| total | | 2 | {2 * n} | {2 * n} draws | |")
