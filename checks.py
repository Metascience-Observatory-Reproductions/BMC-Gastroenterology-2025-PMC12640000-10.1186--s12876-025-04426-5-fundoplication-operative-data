"""Consistency checks that need no random-number generator (except check 5, which tries some).

Run: python checks.py   (numpy and scipy; takes about a minute)
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'BMC-Gastroenterology-2025-PMC12640000-10.1186--s12876-025-04426-5-fundoplication-operative-data.csv', encoding='utf-8')))
COLS = list(rows[0])


def col(name, g=None):
    return np.array([float(r[name]) for r in rows if g is None or r['Group'] == str(g)])


print('1. Group sizes (Group column): ', {g: sum(r['Group'] == str(g) for r in rows) for g in (1, 0)},
      '| Group 1 = sheet rows', min(int(r['Sheet row']) for r in rows if r['Group'] == '1'), '-',
      max(int(r['Sheet row']) for r in rows if r['Group'] == '1'), '(paper: 113 LNF-V, 60 LNF)')

print('\n2. Paper summaries recomputed from the sheets ("ok" = recomputed value rounds to the printed one; otherwise the printed value is shown)')
TAB = [  # (table, variable, column, paper LNF-V, paper LNF)
    ('T1', 'BMI', 'BMI', '24.0 ± 3.86', '24.4 ± 3.45'),
    ('T1', 'LES', 'LES', '9.42 ± 3.24', '9.46 ± 3.30'),
    ('T1', 'DeMeester', 'DeMeester', '18.46 ± 4.31', '18.31 ± 4.14'),
    ('T1', 'Saeed pre', 'Saeed score before the operation', '4.92 ± 0.27', '4.95 ± 0.22'),
    ('T1', 'Gerd-Q pre', 'GERD-Q score before the operation', '11.22 ± 2.20', '10.90 ± 2.01'),
    ('T3', 'Saeed 1 mo', 'Saeed score (1 month after operation)', '3.50 ± 1.01', '2.92 ± 0.72'),
    ('T3', 'Saeed 3 mo', 'Saeed score (3 months after operation)', '4.43 ± 0.67', '3.72 ± 0.59'),
    ('T3', 'Saeed 6 mo', 'Saeed score (6 months after  operation)', '4.98 ± 0.132', '4.68 ± 0.47'),
    ('T3', 'Saeed 12 mo', 'Saeed score (one year after operation)', '4.87 ± 0.39', '4.88 ± 0.32'),
    ('T4', 'Gerd-Q 3 mo', 'GERD-Q score 3 months after operation', '5.20 ± 1.17', '5.70 ± 1.15'),
    ('T4', 'Gerd-Q 6 mo', 'GERD-Q score 6 months after operation', '5.81 ± 1.32', '6.18 ± 1.27'),
    ('T4', 'Gerd-Q 12 mo', 'GERD-Q score 1 year after operation', '6.19 ± 1.33', '6.32 ± 1.36'),
]


def rounds_to(x, printed):
    dec = len(printed.split('.')[1]) if '.' in printed else 0
    return round(x, dec) == float(printed)


n_ok = n_all = 0
for t, v, c, p1, p0 in TAB:
    out = []
    for g, p in ((1, p1), (0, p0)):
        x = col(c, g)
        pm, ps = [q.strip() for q in p.split('±')]
        ok = [rounds_to(x.mean(), pm), rounds_to(x.std(ddof=1), ps)]
        n_ok += sum(ok)
        n_all += 2
        out.append(f'{x.mean():.4f} ± {x.std(ddof=1):.4f}' + ('' if all(ok) else f' (printed {p})'))
    print(f'   {t} {v}: LNF-V {out[0]}; LNF {out[1]}')
print(f'   -> {n_ok} of {n_all} printed means and SDs equal the recomputed value rounded to the printed precision')
MED = [('T1', 'Age', 'Age', '53.0 (45.0,60.0)', '53.5 (38.0,61.0)'),
       ('T1', 'Duration of symptoms', 'Duration of symptoms (months)', '36.0 (12.0,72.0)', '36.0 (22.5,69.0)'),
       ('T2', 'Operation time', 'Time of operatio (min)', '137 (89,164)', '100 (90,114)'),
       ('T2', 'Blood loss', 'Blood loss (ml)', '15 (11,20)', '15 (10,20)'),
       ('T2', 'First flatus', 'Postoperative exhaust time (h)', '37 (31,44)', '24 (24,36)'),
       ('T2', 'Hospital stay', 'Hospital stays (d)', '7 (7,8)', '7 (7,8)')]
print('   Medians (quartiles), with quartiles by NumPy "linear" and by the "weibull" rule (SPSS default), rounded as printed:')
n_med = 0
for t, v, c, p1, p0 in MED:
    res = []
    for g, p in ((1, p1), (0, p0)):
        dec = len(p.split()[0].split('.')[1]) if '.' in p.split()[0] else 0
        fs = []
        for m in ('linear', 'weibull'):
            q = np.percentile(col(c, g), [50, 25, 75], method=m)
            fs.append(f'{q[0]:.{dec}f} ({q[1]:.{dec}f},{q[2]:.{dec}f})')
        n_med += p in fs
        res.append(f'{p}: linear {fs[0]}, weibull {fs[1]} -> {"ok" if p in fs else "DIFFERS"}')
    print(f'   {t} {v}: LNF-V {res[0]}; LNF {res[1]}')
print(f'   -> {n_med} of {2 * len(MED)} printed medians (quartiles) equal one of the two rules')
cnt = lambda c, g, v: int(sum(r[c] == v for r in rows if r['Group'] == str(g)))
print('   T1 counts, LNF-V / LNF: Male', cnt('Male/Female', 1, '1'), '/', cnt('Male/Female', 0, '1'),
      '(printed 59 / 35); Female', cnt('Male/Female', 1, '2'), '/', cnt('Male/Female', 0, '2'),
      '(printed 54 / 26); hiatus hernia', cnt('Hiatus hernia', 1, '1'), '/', cnt('Hiatus hernia', 0, '1'),
      '(90 / 49); erosive oesophagitis', cnt('esophagitis', 1, '1'), '/', cnt('esophagitis', 0, '1'),
      '(73 / 39); Barrett', cnt('Barrett esophageal', 1, '1'), '/', cnt('Barrett esophageal', 0, '1'), '(5 / 5)')
print('   (LNF printed "35(58.3%)" male and "26(43.3%)" female = 61 patients in a group of 60; the sheet has 35 and 25.)')

print('\n3. Printed test statistics against the same tests recomputed from the sheets (printed t or Z, P)')
T = [('T1 BMI', 'BMI', 0.713, 0.477), ('T1 LES', 'LES', -0.072, 0.942), ('T1 DeMeester', 'DeMeester', 0.222, 0.824),
     ('T1 Saeed pre', 'Saeed score before the operation', 0.727, 0.468),
     ('T1 Gerd-Q pre', 'GERD-Q score before the operation', 0.941, 0.348),
     ('T3 Saeed 1 mo', 'Saeed score (1 month after operation)', -3.998, 0.001),
     ('T3 Saeed 3 mo', 'Saeed score (3 months after operation)', -7.018, 0.001),
     ('T3 Saeed 6 mo', 'Saeed score (6 months after  operation)', -6.330, 0.001),
     ('T3 Saeed 12 mo', 'Saeed score (one year after operation)', 0.273, 0.785),
     ('T4 Gerd-Q 3 mo', 'GERD-Q score 3 months after operation', -2.663, 0.008),
     ('T4 Gerd-Q 6 mo', 'GERD-Q score 6 months after operation', -1.320, 0.078),
     ('T4 Gerd-Q 12 mo', 'GERD-Q score 1 year after operation', -0.612, 0.541)]
for name, c, pt, pp in T:
    a, b = col(c, 1), col(c, 0)
    r = stats.ttest_ind(a, b)
    print(f'   {name}: printed t={pt}, P={pp}; Student t on the sheet = {r.statistic:.3f}, P = {r.pvalue:.3f}')
for name, c, pz in [('T2 operation time', 'Time of operatio (min)', 4.184), ('T2 blood loss', 'Blood loss (ml)', 0.157),
                    ('T2 first flatus', 'Postoperative exhaust time (h)', 4.665), ('T2 hospital stay', 'Hospital stays (d)', -0.184),
                    ('T1 age', 'Age', -0.305), ('T1 duration of symptoms', 'Duration of symptoms (months)', -0.887)]:
    u = stats.mannwhitneyu(col(c, 1), col(c, 0))
    print(f'   {name}: printed |Z|={abs(pz)}; Mann-Whitney P = {u.pvalue:.3f} (normal-equivalent |Z| = {stats.norm.isf(u.pvalue / 2):.3f})')

print('\n4. Reproduced columns: rounding and bounds (Group 1 = LNF-V, Group 0 = LNF)')
for c, lo in [('LES', 3), ('DeMeester', 10), ('Time of operatio (min)', 75), ('Blood loss (ml)', 5), ('Postoperative exhaust time (h)', 24)]:
    a, b = col(c, 1), col(c, 0)
    print(f'   {c}: LNF-V min {a.min():g}, {int((a == lo).sum())} cells = {lo}, below {lo}: {int((a < lo).sum())}; '
          f'LNF min {b.min():g}, {int((b == lo).sum())} cells = {lo}, below {lo}: {int((b < lo).sum())}')

print('\n   Range of (mean, sd) that reproduces every unheld LNF-V cell, from linear programming')
SPEC = [('LES', 48, 0, 0.05, 3), ('DeMeester', 48, 113, 0.05, 10), ('Time of operatio (min)', 47, 0, 0.5, 75),
        ('Blood loss (ml)', 47, 113, 0.5, 5), ('Postoperative exhaust time (h)', 47, 226, 0.5, 24)]
for c, seed, pos, tol, lo in SPEC:
    y = col(c, 1)
    x = np.random.RandomState(seed).standard_normal(pos + 113)[pos:]
    m = y > lo
    A, B = [], []
    for xi, yi in zip(x[m], y[m]):
        A += [[1, xi], [-1, -xi]]
        B += [yi + tol, -(yi - tol)]
    res = [linprog(o, A_ub=A, b_ub=B, bounds=[(None, None)] * 2).x for o in ([1, 0], [-1, 0], [0, 1], [0, -1])]
    print(f'   {c}: mean {res[0][0]:.3f} to {res[1][0]:.3f}, sd {res[2][1]:.3f} to {res[3][1]:.3f} ({int(m.sum())} unheld cells)')

print('\n5. BMI against weight / height^2 (derived column, not drawn)')
for g, lab in ((1, 'LNF-V'), (0, 'LNF')):
    R = [r for r in rows if r['Group'] == str(g)]
    kinds = ''
    for r in R:
        calc = float(r['Weight（Kg）']) / (float(r['Height（cm）']) / 100) ** 2
        b = float(r['BMI'])
        kinds += 'E' if abs(b - calc) < 1e-9 else ('r' if abs(round(calc, 1) - b) < 1e-9 else 'x')
    print(f'   {lab}: {kinds.count("E")} rows equal weight/height^2 unrounded, {kinds.count("r")} rows equal it rounded to one decimal, '
          f'{kinds.count("x")} rows equal neither (sheet rows {[int(r["Sheet row"]) for r, k in zip(R, kinds) if k == "x"]})')

print('\n6. LNF group (Group 0, 60 rows): does the start of any seed 0-999 stream, or any position of seeds 47 and 48, give them?')
hits = 0
G0 = {c: col(c, 0) for c in ('LES', 'DeMeester', 'Time of operatio (min)', 'Blood loss (ml)', 'Postoperative exhaust time (h)')}
for seed in range(1000):
    z = np.random.RandomState(seed).standard_normal(60)
    for c, y in G0.items():
        if np.corrcoef(z, y)[0, 1] > 0.8:
            hits += 1
            print('   hit', seed, c)
for seed in (47, 48):
    z = np.random.RandomState(seed).standard_normal(3000)
    for c, y in G0.items():
        best = max(np.corrcoef(z[o:o + 60], y)[0, 1] for o in range(0, 3000 - 60))
        if best > 0.8:
            hits += 1
            print('   hit', seed, c, best)
print(f'   -> {hits} streams with correlation above 0.8 (the five LNF columns are not explained by these)')
