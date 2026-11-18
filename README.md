# Reproducing data in "Postoperative dysphagia and short-term outcomes following laparoscopic floppy Nissen fundoplication combined with V-flap suturing" with a random number generator

**Summary**

- Five columns of the article's supplementary spreadsheets, for all 113 patients of the LNF-V group (Group 1, sheet rows 2-114), equal the output of seeded NumPy legacy normal draws: 565 of 565 cells. "LES" and "DeMeester" (MOESM3) use seed 48; "Time of operatio (min)", "Blood loss (ml)" and "Postoperative exhaust time (h)" (MOESM5) use seed 47.
- The draws are consecutive in each seed (seed 48: positions 0-112 then 113-225; seed 47: 0-112, 113-225, 226-338), so one program drew the columns in order. Each draw is rounded as the sheet prints it, and draws below a lower bound (3, 10, 75, 5 and 24 respectively) are printed at the bound (52 cells).
- The paper presents these values as recorded clinical data of a "retrospective cohort study"; it says nothing about simulation. Its Tables 1-4 are recomputed from these sheets (`checks.py`).
- The same columns for the 60 patients of the LNF group (Group 0) are not reproduced by any generator we tried.

## Paper

Haijun Du, Hongyi Dong, Ying Gao, Chuntao Liu, Xing Du, Diangang Liu. "Postoperative dysphagia and short-term outcomes following laparoscopic floppy Nissen fundoplication combined with V-flap suturing". *BMC Gastroenterology* 25 (2025). DOI: [10.1186/s12876-025-04426-5](https://doi.org/10.1186/s12876-025-04426-5). Europe PMC: [PMC12640000](https://europepmc.org/article/PMC/PMC12640000).

## Table or Dataset

The values are in the article's supplementary spreadsheets: `12876_2025_4426_MOESM3_ESM.xlsx` (baseline characteristics), `..._MOESM5_ESM.xlsx` (operative data), and MOESM1, MOESM2 and MOESM4 (GERD-Q scores, Saeed scores and symptoms). Each has one row per patient (173 rows), with `Name` replaced by `***` and `Group` 1 (LNF-V, 113 patients, sheet rows 2-114) or 0 (LNF, 60 patients, rows 115-174). `BMC-Gastroenterology-2025-PMC12640000-10.1186--s12876-025-04426-5-fundoplication-operative-data.csv` transcribes the five sheets cell for cell (`transcribe_xlsx.py`).

What the paper says they are. Methods: "This retrospective cohort study included patients with gastroesophageal reflux disease (GERD) who underwent LNF-V or LNF between January 2022 and January 2024 at the Department of General Surgery of Xuanwu Hospital, Xiong an Xuanwu Hospital, and Beijing Feng tai Hospital of Traditional Chinese Medicine." and "Operative time, intraoperative blood loss, hospital stay, and postoperative complications were also recorded." Declarations: "The research was based on retrospectively collected, de-identified medical records". Data availability: "All data generated and/or analysed during this study are included in this published article and its supplementary information files." Table 1 (baseline) lists "Mean respiratory pressure of LES" and "DeMeester score"; Table 2 ("Operative data and procedural details of patients") lists "Operation time (min)", "Intraoperative blood loss (ml)" and "Postoperative time to first flatus(h)".

## Finding

```python
import numpy as np

np.random.seed(48)
LES       = np.random.normal(9.366, 3.221, 113)     # draws   0-112
DeMeester = np.random.normal(18.386, 4.188, 113)    # draws 113-225

np.random.seed(47)
time_min  = np.random.normal(128.71, 51.42, 113)    # draws   0-112
blood_ml  = np.random.normal(15.47, 8.47, 113)      # draws 113-225
exhaust_h = np.random.normal(36.6, 11.13, 113)      # draws 226-338

# each column: round (LES, DeMeester to 0.1; the others to 1), then raise values below
# the lower bound (3, 10, 75, 5, 24) to the bound; the 113 rows are the Group == 1 rows
```

- **Ranges.** Normal draws with the means and SDs above; other means and SDs fit as well (`checks.py` 4 gives the ranges, e.g. LES mean 9.364-9.368, SD 3.220-3.222). Sheet values: LES 3.0-18.0, DeMeester 10.0-32.9, time 75-252 min, blood loss 5-40 ml, exhaust time 24-63 h.
- **Lower bounds.** 2 (LES), 5 (DeMeester), 17 (time), 9 (blood loss) and 19 (exhaust time) draws fall below the bound and appear in the sheet exactly at the bound; no sheet value is below it. Some further cells equal the bound because the draw rounds to it.
- **Stream positions.** Consecutive and complete: there is no gap or reseed between columns of one seed. The kit's matches covered 410 of these cells, in fragments, because held cells interrupt the matched runs.
- **Derived columns.** None found in the LNF-V group; BMI is weight / height², not drawn (`checks.py` 5).
- **Disclosure.** The paper does not say the values were simulated or generated.

Run `python replay.py`. It prints, per column, "113 of 113 cells reproduced", and ends with:

`565 of 565 cells reproduced at the printed precision.`

## Published vs generated values

`generated` is the draw at the printed precision; "held" marks a draw below the lower bound that the sheet shows at the bound. Every cell of `compare.csv` (published, unrounded generated value, difference, raw draw) is in the file; the largest absolute difference is 0.049 (one decimal columns) and 0.489 (integer columns), always below half the printed step.

<table>
<tr><th rowspan="2">Sheet row</th><th colspan="2">LES</th><th colspan="2">DeMeester</th><th colspan="2">Time of operatio (min)</th><th colspan="2">Blood loss (ml)</th><th colspan="2">Postoperative exhaust time (h)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>6.2</td><td>6.2</td><td>18</td><td>18.0</td><td>85</td><td>85</td><td>11</td><td>11</td><td>30</td><td>30</td></tr>
<tr><td>3</td><td>5.9</td><td>5.9</td><td>24.2</td><td>24.2</td><td>196</td><td>196</td><td>30</td><td>30</td><td>45</td><td>45</td></tr>
<tr><td>4</td><td>7.3</td><td>7.3</td><td>22.9</td><td>22.9</td><td>176</td><td>176</td><td>17</td><td>17</td><td>36</td><td>36</td></tr>
<tr><td>5</td><td>12.8</td><td>12.8</td><td>26</td><td>26.0</td><td>162</td><td>162</td><td>22</td><td>22</td><td>38</td><td>38</td></tr>
<tr><td>6</td><td>8.9</td><td>8.9</td><td>19.8</td><td>19.8</td><td>75</td><td>75 (draw 74.48, held)</td><td>11</td><td>11</td><td>25</td><td>25</td></tr>
<tr><td colspan="11">...</td></tr>
<tr><td>8</td><td>3</td><td>3.0 (draw 2.68, held)</td><td>14.4</td><td>14.4</td><td>77</td><td>77</td><td>19</td><td>19</td><td>40</td><td>40</td></tr>
<tr><td>9</td><td>11.6</td><td>11.6</td><td>22.7</td><td>22.7</td><td>171</td><td>171</td><td>25</td><td>25</td><td>24</td><td>24</td></tr>
<tr><td colspan="11">...</td></tr>
<tr><td>112</td><td>11.4</td><td>11.4</td><td>13.1</td><td>13.1</td><td>203</td><td>203</td><td>19</td><td>19</td><td>38</td><td>38</td></tr>
<tr><td>113</td><td>9.9</td><td>9.9</td><td>16.4</td><td>16.4</td><td>127</td><td>127</td><td>17</td><td>17</td><td>34</td><td>34</td></tr>
<tr><td>114</td><td>8.6</td><td>8.6</td><td>18.8</td><td>18.8</td><td>86</td><td>86</td><td>14</td><td>14</td><td>33</td><td>33</td></tr>
</table>


## Supporting observations (`python checks.py`)

1. **Group sizes.** Group 1 has 113 rows (sheet rows 2-114) and Group 0 has 60, as in the paper; the reproduced rows are exactly the LNF-V group.
2. **The paper's tables come from these sheets.** 45 of 48 printed means and SDs equal the values recomputed from the sheets at the printed precision (LNF-V LES 9.42 ± 3.24 against 9.4257 ± 3.2395, LNF DeMeester 18.31 against 18.305, LNF Saeed 3 months SD 0.59 against 0.5849). All 12 printed medians (quartiles) equal the recomputation under NumPy's "linear" or "weibull" quartile rule. The printed t values of Tables 1, 3 and 4 equal Student t-tests on the sheets in absolute value (one exception, item 3), and the printed Z values of Tables 1 and 2 are within 0.012 of the Mann-Whitney normal equivalents. The summaries of the reproduced columns, for example Table 2 blood loss 15 (11,20), are therefore computed from them.
3. **Two printed inconsistencies, apart from the generator.** Table 4, 6 months: printed "-1.320, 0.078", while the sheet gives t = -1.774, P = 0.078. Table 1, LNF: "26(43.3%)" women and 35 men make 61 patients in a group of 60; the sheet has 35 and 25.
4. **Parameter ranges.** Linear programming over the unheld cells gives the means and SDs that reproduce every cell, e.g. DeMeester mean 18.385-18.388, SD 4.187-4.189; time mean 128.66-128.72, SD 51.39-51.47 (the replay uses values inside each range).
5. **BMI.** BMI equals weight / (height / 100)² unrounded in all 60 LNF rows. In the 113 LNF-V rows it does so in 55 rows, equals it rounded to one decimal in 53 and equals neither in 5 (sheet rows 13, 14, 15, 42, 60).
6. **LNF group.** The same five columns for the 60 LNF patients are not reproduced: no seed 0-999 start, and no position of seeds 47 and 48, correlates above 0.8 with any of them. They also follow other bounds: DeMeester has a value of 9.4 (below 10) and exhaust time has 32 cells at 24 and one at 10.

## Not explained

- **The LNF group (Group 0, 60 rows), all five columns.** Not reproduced by any generator tried (`checks.py` 6; `screen/out_MOESM5` and `screen/out_MOESM3_g0` for the detector runs). They may come from another seed or program, from other generators not covered, or be recorded values.
- **Other columns.** `rngdetect screen` (CPU, default index, `screen/summary.txt`) found nothing further in: both groups of MOESM5 (including "Hospital stays (d)" and the LNF group's five columns), the LNF group's Age, Height, Weight, BMI, Duration of symptoms, LES and DeMeester, the LNF-V group's Age, Height, Weight, BMI and Duration of symptoms (MOESM3), and the pre- and post-operative Saeed and GERD-Q scores (MOESM1, MOESM2). The binary and few-valued columns (sex, oesophagitis, Barrett, hiatus hernia, symptoms in MOESM4, many score columns) carry too few distinct values for a screen to decide. The run on the whole of MOESM3 stopped at its 600 s limit (it reports only LES and DeMeester); its columns were re-screened in the two smaller runs above, except the binary ones.
- **Why the bounds.** The sheets show values at 3, 10, 75, 5 and 24 where draws fell below them; the paper does not explain these.
- **How the values entered the paper.** A match shows equality only.

## Open checks

- A dissertation, preprint or conference version of this work by the same authors was not searched for or compared.
- The exact mean and SD used are not unique (ranges above); the original program is unknown.
- Whether the LNF group columns come from another seed, program or recorded measurements.
- The authors' original (identifiable) records were not available.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, supplementary spreadsheets of the paper, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- `np.random.normal(mean, sd, n)` after `np.random.seed(s)` equals `mean + sd * z` for the standard-normal stream `z` of `RandomState(s)`; a second call continues the same stream (checked bitwise for seed 48). Positions above count normals in that stream (NumPy's legacy polar method makes them in pairs, so an odd count of 113 leaves the next column starting on the cached second value of a pair; the next call picks it up).
- The replay draws the columns in the order of the seed's stream; reordering the columns of one seed would break the match.
- "Held" cells: `value = max(draw, bound)` before rounding; the bounds are integers, so rounding before or after gives the same cell.

## Related reproductions

None: no author of this paper appears in another flagged paper's author list in `rng_europepmc_screen/`.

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
| F1B1 | 12876_2025_4426_MOESM3_ESM.xlsx [Sheet1], column 'LES' | `np.random.seed(48)`, then `np.random.normal(9.366, 3.221, 113)` | — | 0–112 | 111 of 111 |
| F1B2 | 12876_2025_4426_MOESM3_ESM.xlsx [Sheet1], column 'DeMeester' | `np.random.seed(48)`, then `np.random.normal(18.386, 4.188, 171)` | — | 113–170 | 58 of 58 |
| F1B3 | 12876_2025_4426_MOESM3_ESM.xlsx [Sheet1], column 'DeMeester' | `np.random.seed(48)`, then `np.random.normal(18.39, 4.19, 219)` | — | 194–218 | 25 of 25 |
| F1B4 | 12876_2025_4426_MOESM3_ESM.xlsx [Sheet1], column 'DeMeester' | `np.random.seed(48)`, then `np.random.normal(18.39, 4.2, 188)` | — | 173–187 | 15 of 15 |
| F2B1 | 12876_2025_4426_MOESM5_ESM.xlsx [Sheet1], column 'Blood loss (ml)' | `np.random.seed(47)`, then `np.random.normal(15.47, 8.47, 227)` | — | 113–226 | 105 of 105 |
| F2B2 | 12876_2025_4426_MOESM5_ESM.xlsx [Sheet1], column 'Time of operatio (min)' | `np.random.seed(47)`, then `np.random.normal(128.71, 51.42, 113)` | — | 0–112 | 96 of 96 |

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
| `README.md` | this write-up |
| `BMC-Gastroenterology-2025-PMC12640000-10.1186--s12876-025-04426-5-fundoplication-operative-data.csv` | the five supplementary sheets, transcribed (173 rows) |
| `transcribe_xlsx.py` | builds that CSV from the spreadsheets (needs openpyxl) |
| `replay.py` | regenerates the 565 cells with NumPy, writes `compare.csv`, exits non-zero on any mismatch |
| `compare.csv` | published, generated, difference and raw draw for each cell |
| `checks.py` | checks that need no generator, and the LNF-group search |
| `screen/` | inputs (`in/`), outputs (`out_*/`), logs and `summary.txt` of the `rngdetect` runs on the other columns |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) received no financial support for the research, authorship, and/or publication of this article."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
