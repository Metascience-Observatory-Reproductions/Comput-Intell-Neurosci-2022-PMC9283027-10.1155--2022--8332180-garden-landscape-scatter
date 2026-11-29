# Reproducing data in "Construction of Garden Landscape Design System Based on Multimodal Intelligent Computing and Deep Neural Network" with a random number generator

**Summary**

- The 800 plotted squares of **Figure 4** (1600 coordinates: x and y of each square) equal the output of NumPy's legacy generator after `np.random.seed(42)`: x is draws 0-799 and y is draws 800-1599 of `np.random.uniform(-1, 1)`. All 1600 coordinates reproduce.
- The caption calls the plot "Formatting distribution of garden landscape image sequence." The article does not say the points were generated, simulated or illustrative.
- The marker colours follow a third block of the same stream (draws 1600-2399) in rank order (Spearman 0.99993); this is an ordering check, not counted as reproduced.
- Three other plots (Figures 1, 5, 8) and Table 1 were also read and screened: no generator matched (see "Not explained").

## Paper

Xueyong Yu, Heng Yu, Chunjing Liu. "Construction of Garden Landscape Design System Based on Multimodal Intelligent Computing and Deep Neural Network". *Computational Intelligence and Neuroscience*, 2022, article 8332180. DOI: [10.1155/2022/8332180](https://doi.org/10.1155/2022/8332180). Europe PMC: [PMC9283027](https://europepmc.org/article/PMC/PMC9283027).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 4 (page 6 of the PDF) is a scatter plot of 800 coloured squares on axes running from -1 to 1, with a colour bar. The axes are titled "Sampling ratio value" (x) and "Numerical distribution of landscape image sequence" (y). The caption reads (Figure 4): "Formatting distribution of garden landscape image sequence." The text cites it once (Section 4.2): "the feature cube then goes through the multimodal convolution layer as shown in Figure 4 to extract spatiotemporal features to generate a new feature cube." There is no Methods section. The Data Availability statement says: "The data used to support the findings of this study are available from the corresponding author upon request."

The article describes software only loosely: the Abstract says "the neural network module of MATLAB software is used to extract the spatiotemporal features of the dynamic garden landscape image". Table 2 of the article contains the code fragments `Ax.set_xlabel('Numerical distribution')` and `Ax.set_ylabel('Analytical spaces')`, which look like matplotlib calls. The only figure the article describes as random is Figure 8: "Random initialization distribution of multimodal data."

The points are vector graphics in the PDF. `extract_figure_points.py` reads the centre of each square and converts it to axis units with the figure's own tick marks (largest tick residual 0.00002); `Comput-Intell-Neurosci-2022-PMC9283027-10.1155--2022--8332180-garden-landscape-scatter.csv` holds the result.

## Finding

The program below generates every reproduced value. The colour array is the inferred third block and is not compared.

```python
import numpy as np

np.random.seed(42)
x = np.random.uniform(-1, 1, 800)  # Figure 4, "Sampling ratio value"
y = np.random.uniform(-1, 1, 800)  # Figure 4, "Numerical distribution of landscape image sequence"
c = np.random.uniform(-1, 1, 800)  # marker colour (inferred from its ordering; not counted as reproduced)
print(x[:3], y[:3], c[:3])
```

- **Ranges and distribution:** uniform on [-1, 1] for x and y, so the page position is a straight line in the raw draw with round constants (-1 + 2 u; `checks.py` item 2).
- **Stream positions:** x is draws 0-799, y draws 800-1599, in the order the PDF draws the squares (square *i* is (x[i], y[i])). The colour block is draws 1600-2399.
- **Derived columns:** none.
- **Precision:** the PDF stores page coordinates as float32. The largest difference between a plotted position and the generated value is 3.1e-05 axis units (0.0022 pt); `replay.py` accepts 0.01 pt (1.4e-4 axis units). Chance level: of seeds 0-19999, only 42 reproduces even the first five x values at this tolerance (`checks.py` item 3).
- The article does not say these values were simulated.

The generated-kit table under "Generator details" lists "0 of 798" for each block because the kit compares page coordinates in pt with a tolerance of 1e-8, tighter than the float32 storage of the PDF (differences of up to 0.002 pt). Its fits are in the same stream positions, and its code maps draws to page positions with the same constants as the table's fitted line (-1 + 2 u in axis units); `replay.py` compares in axis units at 0.01 pt.

Replay: `python replay.py` prints `1600 of 1600 plotted coordinates reproduced (tolerance 0.00014 axis units = 0.01 pt)` and writes `compare.csv`.

## Published vs generated values

Published values are read from the figure (axis units); the figure prints no digits, so four decimals are shown. All 800 squares are in `compare.csv`.

<table>
<tr><th rowspan="2">square</th><th colspan="2">Sampling ratio value (x)</th><th colspan="2">Numerical distribution of landscape image sequence (y)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>-0.2509</td><td>-0.2509</td><td>0.4145</td><td>0.4145</td></tr>
<tr><td>2</td><td>0.9014</td><td>0.9014</td><td>-0.6949</td><td>-0.6949</td></tr>
<tr><td>3</td><td>0.4640</td><td>0.4640</td><td>0.1526</td><td>0.1526</td></tr>
<tr><td>4</td><td>0.1973</td><td>0.1973</td><td>0.2134</td><td>0.2134</td></tr>
<tr><td>5</td><td>-0.6880</td><td>-0.6880</td><td>-0.1517</td><td>-0.1517</td></tr>
<tr><td>798</td><td>0.1303</td><td>0.1303</td><td>-0.8412</td><td>-0.8412</td></tr>
<tr><td>799</td><td>0.3933</td><td>0.3933</td><td>-0.8287</td><td>-0.8287</td></tr>
<tr><td>800</td><td>0.8450</td><td>0.8450</td><td>0.7884</td><td>0.7884</td></tr>
</table>


## Figure overlays

Red ring: a published square that the generator reproduces; black `+`: the generated value; grey ring: a square that is not reproduced (none here).

![Figure 4: 800 of 800 squares reproduced](overlays/figure_4_overlay.png)

Figure 4 of Yu et al. 2022 (CC BY 4.0), with markers added.

## Blocks by seed

One generator (NumPy legacy `RandomState`, uniform) and one seed.

| seed | generator | blocks | cells | draws used (0-based) | where |
|---|---|---|---|---|---|
| 42 | `numpy_legacy:uniform` (`np.random.seed(42); np.random.uniform(-1, 1)`) | 2 | 1600 | 0-1599 | Figure 4, x and y of the 800 squares |
| total | | 2 | 1600 | 1600 draws | |


The seed is used once and the draws are consecutive: x then y, with no gap and no draws in between. The marker-colour block (draws 1600-2399) is not part of this table.

## Supporting observations

Run `python checks.py`:

1. Figure 4 has 800 squares; x in [-0.9899, 0.9994], y in [-0.9907, 0.9988].
2. Page position = 102.3617 + 143.6548 u (x) and 214.2681 - 133.7904 u (y), largest residual 0.0014 pt; in axis units x = -1 + 2 u and y = -1 + 2 u.
3. Seeds 0-19999: only seed 42 reproduces the first five x values.
4. At no other offset of the seed-42 stream (1-2999) do 800 draws equal the plotted x values.
5. Marker colour level versus raw draws: Spearman 0.99993 at offset 1600; largest |rho| at any other offset 0-3199 is 0.137. The PDF's fill colours are not exactly viridis (they look colour-converted), so this is an ordering check only.

## Not explained

- **Figures 1, 5 and 8, Table 1.** Figure 1 (492 dots in two classes, page 4), Figure 5 (two bar panels, 20 and 10 bars), Figure 8 (two 100-point lines) and the eight values of Table 1 were read from the article (`extract_figure_points.py`, `points.csv`) and screened with `rngdetect screen` on the CPU (main index, ordered, sorted and trend matchers, no `--deep`): no hits (`screen/screen_summary.txt`). Figure 8 is described as a random initialization; no generator was identified for it. Absence of a hit does not exclude a generator that is not in the index.
- Figures 2, 3, 6, 7, 9 are raster images, flow diagrams, a polar chart or a 3-D wire plot and were not read.
- **Marker colours** reproduce only as a ranking.
- How the values entered the article is unknown. The plot could be an illustration whose points were generated for display; the article does not say so.

## Open checks

- Ask the authors for the plotting script and the source data of Figure 4.
- Check whether a Python (matplotlib) workflow is consistent with the article's mention of MATLAB.

## Status

- Found with `rngdetect` version 0.1.0 (PDF figure screen of Europe PMC open-access articles, 2026-11-28).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

`np.random.uniform(-1, 1, n)` on a `RandomState` equals `-1 + 2 * random_sample(n)` (53-bit doubles from two 32-bit Mersenne Twister words each); the detector's name for the stream is `numpy_legacy:uniform`. `replay.py` seeds once and draws x then y. Square positions come from `page.get_drawings()` rectangles; the calibration is a least-squares line through the tick marks.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC9283027.1/PMC9283027.1.pdf [page 6], x 'p6-fam0' | `np.random.seed(42)`, then `102.36171248420347 + 143.65467410015896 * np.random.random_sample(800)` | `rng(42)`, then `102.36171248420347 + 143.65467410015896 * rand(800, 1)` | 0–799 | 0 of 798 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC9283027.1/PMC9283027.1.pdf [page 6], y 'p6-fam0' | `np.random.seed(42)`, then `214.26869157511723 + -133.79100304031044 * np.random.random_sample(1600)` | `rng(42)`, then `214.26869157511723 + -133.79100304031044 * rand(1600, 1)` | 800–1599 | 0 of 798 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Comput-Intell-Neurosci-2022-PMC9283027-10.1155--2022--8332180-garden-landscape-scatter.csv` | Figure 4's 800 squares as read from the PDF (axis units, page position, fill colour) |
| `points.csv`, `axes.csv` | every extracted mark of Figures 1, 4, 5, 8 and the tick calibration |
| `extract_figure_points.py` | reads the points from `sources/10.1155--2022--8332180.pdf` |
| `replay.py` | regenerates Figure 4 and compares all 1600 coordinates; writes `compare.csv` |
| `compare.csv` | published, generated, diff for every coordinate |
| `checks.py` | supporting observations |
| `make_overlays.py`, `overlays/` | the overlay image |
| `make_tables.py` | prints the README tables from `compare.csv` |
| `screen/` | CSVs of the other figures and the screen summary |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgments). "This work was supported by Liaocheng University."
