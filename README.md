# Reproducing data in "Construction of a Cox proportional hazards regression model for prognosis after CIR in patients with intrahepatic cholangiocarcinoma based on composite blood-based inflammatory indices" with a random number generator

**Summary**

- The supplementary file `Table1.xlsx` holds one row per patient for the 185 patients of the study. In it, the follow-up time `Time(month)` of all 98 favorable-prognosis patients equals NumPy's first 98 normal draws after `np.random.seed(42)`, as `23.6596 + 0.3 × z` capped at 24 months and rounded to 2 decimals. 90 values match directly; the other 8 are printed as 24 at exactly the rows where the draw exceeds 24.
- The `Pathology ID` of all 185 patients equals Python's `random.seed(42); random.sample(range(1000, 10000), 185)`, written as `ICC-` plus 8 digits, in sheet order.
- The paper presents the sheet as clinical data: "Clinical data were extracted from pre-existing electronic medical records of 185 ICC patients" (Methods), and "The original contributions presented in the study are included in the article/Supplementary Material" (Data availability statement). No sentence says that any value was generated.
- The sheet is the analysed dataset: it reproduces all 8 mean ± SD pairs of Tables 1 and 2, and the count pairs and χ² values of 14 of the 15 categorical variables in Table 1 (the sheet has no column for adjuvant therapy). The Kaplan–Meier curves of Figure 4 do not come from it: their time axis runs to 84 months with patients still at risk, while the sheet's times end at 24 months.

## Paper

Chun Zhang, Dalu Liu and Xuecui Ge. "Construction of a Cox proportional hazards regression model for prognosis after CIR in patients with intrahepatic cholangiocarcinoma based on composite blood-based inflammatory indices". *Frontiers in Oncology* 16, 1905407 (2026). DOI: [10.3389/fonc.2026.1905407](https://doi.org/10.3389/fonc.2026.1905407). Europe PMC: [PMC13864427](https://europepmc.org/article/PMC/PMC13864427).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at <https://doi.org/10.3389/fonc.2026.1905407> and download its Supplementary Material, `Table1.xlsx` (also on <https://pmc.ncbi.nlm.nih.gov/articles/PMC13864427/>). On the sheet `Sheet1`, rows 2–186 are the 185 patients. The reproduced cells are column B, `Time(month)`, rows 2–99 (the 98 rows with `Prognosis` 0, the favorable group), and column K, `Pathology ID`, rows 2–186. `supplementary_table1_sheet1.csv` in this repository is a transcription of the whole sheet, with its sheet row number in the first column, so it can be checked against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Oncology-2026-PMC13864427-10.3389--fonc.2026.1905407-icc-follow-up-times.git
   cd Frontiers-in-Oncology-2026-PMC13864427-10.3389--fonc.2026.1905407-icc-follow-up-times
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The follow-up times use NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed between NumPy versions. The IDs use Python's built-in `random` module (Mersenne Twister; checked with Python 3.13). `replay.py` needs only NumPy; SciPy is for `checks.py`, PyMuPDF and matplotlib for `make_overlays.py`.
4. **Run the replay.**
   ```
   python replay.py
   ```
   Output:
   ```
   Supplementary Table1.xlsx, Sheet1
   Time(month), favorable group, sheet rows 2-99:
     np.random.seed(42); np.random.normal(23.6596, 0.3, 98), draws 0-97; capped at 24; 2 decimals
     98 of 98 reproduced (90 directly, 8 at the 24-month cap where the generated value exceeds 24)
     largest |published - generated| below the cap: 0.00491 (printed step 0.01)
   Pathology ID, sheet rows 2-186:
     random.seed(42); random.sample(range(1000, 10000), 185), as 'ICC-%08d'
     185 of 185 reproduced

   283 of 283 cells reproduced.
   ```
   Success is the last line `283 of 283 cells reproduced.` and exit status 0. The script writes `compare.csv` with the published value, the exact generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np, random
   np.random.seed(42)
   t = np.minimum(np.random.normal(23.6596, 0.3, 5), 24)
   print(np.round(t, 2))
   random.seed(42)
   print(["ICC-%08d" % n for n in random.sample(range(1000, 10000), 3)])
   ```
   prints
   ```
   [23.81 23.62 23.85 24.   23.59]
   ['ICC-00002824', 'ICC-00001409', 'ICC-00005506']
   ```
   These are the sheet's `Time(month)` in cells B2 (23.81), B3 (23.62), B4 (23.85), B5 (24) and B6 (23.59), and its `Pathology ID` in cells K2 (ICC-00002824), K3 (ICC-00001409) and K4 (ICC-00005506).

## Dataset

`Table1.xlsx` (`Sheet1`) has 185 rows and 25 columns: `Prognosis` (0 favorable, 1 unfavorable), `Time(month)`, 17 demographic, clinical and pathological columns including `Pathology ID`, and the six inflammatory indices NLR, PLR, SIRI, SII, LMR and CAR. Rows 2–99 are the 98 favorable patients and rows 100–186 the 87 unfavorable ones. What the paper says about these data:

- Methods, Study population: "Clinical data were extracted from pre-existing electronic medical records of 185 ICC patients." and "Grouping was performed according to 1-year follow-up outcomes, yielding a favorable prognosis group (n = 98) and an unfavorable prognosis group (n = 87)."
- Methods, Follow-up and prognostic assessment: "In addition, patients were followed for up to a maximum of 24 months post-surgery for Kaplan–Meier disease-free survival analysis."
- Results, Survival analysis: "the follow-up observation period was extended, with the overall follow-up duration ranging from 7 to 24 months (mean: 17.81 ± 1.65 months)."
- Data availability statement: "The original contributions presented in the study are included in the article/Supplementary Material."

A search of the article XML for "simulat", "random", "synthetic", "seed", "hypothetical", "illustrat" and "example" finds no sentence about generated, simulated or example values. The Statistical analysis section names GraphPad and "R software (version 4.3.1)"; it does not mention Python.

## Finding

```python
import random

import numpy as np

# Follow-up time, Time(month), favorable group (Prognosis 0), sheet rows 2-99
np.random.seed(42)
time_favorable = np.random.normal(23.6596, 0.3, 98)   # normal draws 0-97
time_favorable = np.minimum(time_favorable, 24)        # values above 24 become 24
time_favorable = np.round(time_favorable, 2)           # 2 decimals

# Pathology ID, all 185 patients, sheet rows 2-186
random.seed(42)
id_numbers = random.sample(range(1000, 10000), 185)    # 185 distinct numbers 1000-9999
pathology_id = []
for number in id_numbers:
    pathology_id.append("ICC-%08d" % number)           # e.g. ICC-00002824

print(time_favorable.tolist())
print(pathology_id)
```

- **Follow-up times, 98 of 98.** Normal with mean 23.6596 and SD 0.3 months, capped at 24 and rounded to 0.01. The 90 values under the cap are within 0.005 of the generated values (largest difference 0.00491). At the 8 rows printed as 24 (sheet rows 5, 8, 22, 33, 67, 73, 75 and 84), the generated value is between 24.066 and 24.215, and no other row's generated value exceeds 24.
- **Stream positions.** Draws 0–97 of seed 42, in sheet order: draw 0 is row 2, draw 97 is row 99.
- **Pathology IDs, 185 of 185.** Python's `random.sample` from seed 42, in sheet order, across both groups.
- **The constants.** The SD is round (0.3). The mean is not: every mean from 23.65905 to 23.65969 reproduces all 98 values with SD 0.3, but 23.66 misses one value (row 44) by 0.0003 beyond the rounding step. The replay kit's fit, `normal(23.6596, 0.3001)`, also reproduces every value.
- **Not reproduced.** The 87 unfavorable-group times (rows 100–186) and all other columns (see "Not explained").
- The paper does not say that any value was simulated or generated.

Running and checking it: see "How to reproduce".

## Published vs generated values

Built from `compare.csv` (all 283 cells are there).

| sheet row | draw | Time(month) published | generated, capped at 24 and rounded | generated (exact) |
|---|---|---|---|---|
| 2 | 0 | 23.81 | 23.81 | 23.8086 |
| 3 | 1 | 23.62 | 23.62 | 23.6181 |
| 4 | 2 | 23.85 | 23.85 | 23.8539 |
| 5 | 3 | 24 | 24.00 | 24.1165 |
| 6 | 4 | 23.59 | 23.59 | 23.5894 |
| 7 | 5 | 23.59 | 23.59 | 23.5894 |
| 8 | 6 | 24 | 24.00 | 24.1334 |
| 97 | 95 | 23.22 | 23.22 | 23.2205 |
| 98 | 96 | 23.75 | 23.75 | 23.7484 |
| 99 | 97 | 23.74 | 23.74 | 23.7379 |

| sheet row | Pathology ID published | generated |
|---|---|---|
| 2 | ICC-00002824 | ICC-00002824 |
| 3 | ICC-00001409 | ICC-00001409 |
| 4 | ICC-00005506 | ICC-00005506 |
| 99 | ICC-00009348 | ICC-00009348 |
| 100 | ICC-00009085 | ICC-00009085 |
| 185 | ICC-00008953 | ICC-00008953 |
| 186 | ICC-00004510 | ICC-00004510 |

## Figure 4 compared with the Supplementary Material (Table1.xlsx)

Figure 4 shows six Kaplan–Meier curves of disease-free survival against "Time (months)", each with a number-at-risk table every 6 months from 0 to 90. Its caption: "Survival curves [ (A) effect of Child–Pugh class on DFS; (B) effect of degree of differentiation on DFS; (C) effect of NLR on DFS; (D) effect of PLR on DFS; (E) effect of SII on DFS; (F) effect of LMR on DFS]". The Results give the cutoffs: "The median values of each index from all patients were adopted as the cutoff thresholds, with NLR = 3.52, PLR = 141.35, SII = 710.56, and LMR = 3.91." `figure_4_number_at_risk.csv` transcribes the 12 number-at-risk rows from the figure. `checks.py` recomputes them from the sheet (event = `Prognosis` 1 at `Time(month)`; for C–F, groups split at the stated cutoffs) and writes `figure_comparison.csv`.

| panel | figure n (group 0 / 1) | sheet n | at risk at 24 months, figure | sheet | figure's last time with patients at risk | sheet's longest time |
|---|---|---|---|---|---|---|
| A Child-Pugh class | 91 / 94 | 91 / 94 | 85 / 90 | 4 / 4 | 84 / 60 | 24 |
| B Differentiation | 103 / 82 | 103 / 82 | 97 / 78 | 6 / 2 | 84 / 66 | 24 |
| C NLR | 112 / 73 | 99 / 86 | 105 / 70 | 5 / 3 | 84 / 60 | 24 |
| D PLR | 98 / 87 | 94 / 91 | 92 / 83 | 6 / 2 | 84 / 66 | 24 |
| E SII | 122 / 63 | 96 / 89 | 115 / 60 | 7 / 1 | 84 / 60 | 24 |
| F LMR | 148 / 37 | 92 / 93 | 139 / 36 | 3 / 5 | 84 / 60 | 24 |

- **No panel plots the sheet's times.** In the figure, the numbers at risk first fall at 18 months, and patients remain at risk up to 84 months. In the sheet, all 87 events (unfavorable group) are at 7–12 months and all 98 favorable patients are censored at 22.87–24 months. Of the 192 number-at-risk entries, 8 agree with a nonzero count (months 0 and 6, panels A and B), 34 agree because both are 0, and 150 differ.
- **Group sizes.** Panels A and B have the sheet's group sizes (Child-Pugh A/B 91/94, differentiation 103/82). Panels C–F do not: at the stated cutoffs, the sheet splits NLR 99/86, PLR 94/91, SII 96/89 and LMR 93/92. The sheet's medians (3.5, 140.5, 709.2 and 3.9) also differ from the stated cutoffs. No LMR threshold splits the sheet 148/37.
- **The stated follow-up summary.** The sheet's times have range 7–24 and mean 17.81, as stated, but SD 6.22 against the stated 1.65.

## Figure overlays

Bottom half of the image: the published Figure 4 with the Kaplan–Meier curves recomputed from the sheet drawn on it in black (solid group 0, dashed group 1). Each sheet time is marked on its curve: red for the 98 reproduced favorable-group times, blue for the 87 unfavorable-group times (the events). The axes are calibrated from the figure's own tick marks. Each panel also gives the sheet's group sizes.

![Fig. 4: published, and with the Supplementary Table1.xlsx values drawn on top](overlays/figure_4_overlay.png)

Fig. 4 of Zhang et al. 2026 (CC BY 4.0), with the Supplementary Table1.xlsx values drawn on top.

## Blocks by seed

Two generators, each seeded once with 42: NumPy's legacy `RandomState` and Python's built-in `random` module (table built from `compare.csv`).

| seed | generator | blocks | cells | draws used | where |
|---|---|---|---|---|---|
| 42 | NumPy legacy `RandomState`, `normal` | 1 | 98 | normal draws 0–97 | `Time(month)`, B2:B99 |
| 42 | Python `random`, `sample(range(1000, 10000), 185)` | 1 | 185 | sampled numbers 0–184 | `Pathology ID`, K2:K186 |
| total | | 2 | 283 | | |

The two generators keep separate states, so the blocks share no draws. Each block starts at its generator's first output after seeding and runs in sheet order.

## Supporting observations

`python checks.py` prints these, with the numbers:

1. **The sheet is the dataset behind Tables 1 and 2.** All 8 printed mean ± SD pairs (age, BMI and the six indices, both groups) equal the sheet's to 2 decimals. The printed count pairs and χ² values (Pearson, no continuity correction) of 14 of Table 1's 15 categorical rows also equal the sheet's. Table 1 also lists "Adjuvant therapy" (YES 40 / 51), for which the sheet has no column.
2. **The printed t values come from the rounded summaries, not the rows.** All 8 printed t values equal Student's t computed from the printed, rounded mean ± SD and n (for example SIRI 0.907, CAR 1.360). None equals the t computed from the sheet's rows (SIRI 0.766, CAR 1.247).
3. **Follow-up times.** The range 7–24 months and the mean 17.81 equal the sheet's; the stated SD 1.65 does not (sheet: 6.22). The favorable group spans 22.87–24.00 (8 rows at exactly 24), the unfavorable group 7.00–12.00 (13 rows at exactly 12).
4. **The cap.** The 8 rows at 24.00 are exactly the rows where `23.6596 + 0.3 z` exceeds 24. The largest generated value at the other 90 rows is 23.977.
5. **Kaplan–Meier cutoffs and Figure 4** (see the section above, and `figure_comparison.csv`).
6. **The unfavorable-group times are not a straight-line map of seed-42 normal draws.** Over start positions 0–4999, the best line through the 74 values below 12 leaves a largest residual of 3.17 months; a reproduction needs 0.005.
7. **The categorical columns do not follow the uniform draws of either seed-42 stream.** The largest correlation of any level indicator with a window of draws (start positions 0–3799) is 0.46 for Python `random` and 0.47 for NumPy.

## Not explained

- **The 87 unfavorable-group times** (rows 100–186, 7.00–12.00 months, 13 of them exactly 12). They are not a linear map of seed-42 normal draws (observation 6), and the CPU screen found no generator for them (below).
- **The other columns.** These are age, BMI, the six indices and the 14 categorical columns other than `Pathology ID`. The nine numeric columns were screened with `rngdetect` 0.6.1 on the CPU (ordered, sorted and trend passes against every generator and seed of its main index; no `--deep`). There were nine files of three columns each, covering the favorable rows, the unfavorable rows and all 185 rows. All nine finished within the time limit. The only match was the favorable-group `Time(month)` block above, found in the favorable and the all-rows files (files and output in `screen/`). Each categorical column was also correlated, level by level and within each group, with the uniform draws of NumPy seed 42 (fresh, or after the 98 normal draws) and of Python seed 42 (after the ID sample), at start positions 0–3799. No correlation was above 0.47 (observation 7); a column drawn as `u < p` from one of these streams would correlate at 0.69 or more.
- **The mean 23.6596.** It is not a round number. The program that drew these times may have computed it from something else; no candidate was found.
- **Figure 4.** Its curves, group sizes for panels C–F and time axis do not follow from the sheet; where its data come from is not known.
- **The stated follow-up SD** (1.65 months) and **the KM cutoffs** (3.52, 141.35, 710.56, 3.91) do not equal the sheet's values (6.22; medians 3.5, 140.5, 709.2, 3.9).

## Open checks

- The multivariable Cox model of Table 3, the ROC analysis, the calibration and decision curves (Figure 3) and the log-rank P values were not refitted from the sheet.
- No earlier version of this work (thesis, preprint, conference paper) was searched for.
- A `--deep` (GPU) screen of the other columns was not run on this shared machine.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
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
| F1B1 | Table1.xlsx [Sheet1], column 'Time(month)', B2:B99 | `np.random.seed(42)`, then `np.random.normal(23.6596, 0.3001, 98)` | — | 0–97 | 90 of 90 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `supplementary_table1_sheet1.csv` | `Table1.xlsx`, `Sheet1`, transcribed: all 185 rows and 25 columns, with the sheet row number |
| `replay.py` | regenerates the 98 favorable-group times (NumPy) and the 185 pathology IDs (Python `random`); writes `compare.csv` |
| `compare.csv` | sheet row, cell, column, draw, published, exact generated value and difference for each of the 283 cells |
| `checks.py` | Tables 1 and 2 recomputed, follow-up summary, cap, cutoffs, Figure 4 number-at-risk comparison; writes `figure_comparison.csv` |
| `figure_4_number_at_risk.csv` | the 12 number-at-risk rows of Figure 4, transcribed from the published figure |
| `figure_comparison.csv` | per panel and group: figure and sheet numbers at risk at 0–90 months |
| `make_overlays.py` | draws the sheet's Kaplan–Meier curves on Figure 4; writes `overlays/figure_4_overlay.png` (needs the article PDF in `sources/`) |
| `overlays/figure_4_overlay.png` | Figure 4 as published and with the sheet's curves drawn on it |
| `screen/` | the column files screened with `rngdetect` and the screen's output |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was not received for this work and/or its publication."
