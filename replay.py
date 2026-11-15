"""Regenerate five columns of the supplementary spreadsheets (LNF-V group) with NumPy only.

One program, two seeded legacy NumPy streams, each column drawn in order:

    np.random.seed(48);  LES       = normal(9.366, 3.221, 113)    # stream positions   0-112
                         DeMeester = normal(18.386, 4.188, 113)   # stream positions 113-225
    np.random.seed(47);  Time      = normal(128.71, 51.42, 113)   # stream positions   0-112
                         Blood     = normal(15.47, 8.47, 113)     # stream positions 113-225
                         Exhaust   = normal(36.6, 11.13, 113)     # stream positions 226-338

Each draw is rounded as the sheet prints it (one decimal for LES and DeMeester, integers for the
others) and held at a lower bound (LES 3, DeMeester 10, Time 75, Blood 5, Exhaust 24). The 113
rows are the rows of the sheets with Group == 1 (the LNF-V group, sheet rows 2-114).

Writes compare.csv (published, generated, diff per cell) and exits non-zero unless every cell
is reproduced at the printed precision.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CSV = HERE / 'BMC-Gastroenterology-2025-PMC12640000-10.1186--s12876-025-04426-5-fundoplication-operative-data.csv'

N = 113
# column, seed, stream position of its first draw (documentation), mean, sd, decimals printed, lower bound
# The columns of one seed must be listed in the order they are drawn.
RECIPE = [
    ('LES',                            48,   0,   9.366,  3.221, 1,  3.0),
    ('DeMeester',                      48, 113,  18.386,  4.188, 1, 10.0),
    ('Time of operatio (min)',         47,   0, 128.71,  51.42,  0, 75.0),
    ('Blood loss (ml)',                47, 113,  15.47,   8.47,  0,  5.0),
    ('Postoperative exhaust time (h)', 47, 226,  36.6,   11.13,  0, 24.0),
]

rows = list(csv.DictReader(open(CSV, encoding='utf-8')))
g1 = [r for r in rows if r['Group'] == '1']
assert len(g1) == N and [r['Sheet row'] for r in g1] == [str(i) for i in range(2, 2 + N)]

out = [{'Sheet row': r['Sheet row'], 'Group': r['Group']} for r in g1]
head = ['Sheet row', 'Group']
n_ok = n_all = 0
streams = {}                                        # one RandomState per seed, drawn in order
for col, seed, pos, mean, sd, dec, lo in RECIPE:
    if seed not in streams:
        streams[seed] = np.random.RandomState(seed)     # np.random.seed(seed)
    raw = streams[seed].normal(mean, sd, N)            # the generator's output, 113 draws in order
    gen = np.maximum(raw, lo)                       # held at the lower bound
    ok = 0
    for i, r in enumerate(g1):
        pub = float(r[col])
        printed = round(float(gen[i]), dec)         # as the sheet prints it
        good = abs(printed - pub) < 0.5 * 10 ** -dec * 1e-6
        ok += good
        d = pub - float(gen[i])
        out[i].update({f'{col}_published': r[col], f'{col}_generated': repr(float(gen[i])),
                       f'{col}_diff': '0' if d == 0 else f'{d:.2e}', f'{col}_raw_draw': repr(float(raw[i]))})
    head += [f'{col}_published', f'{col}_generated', f'{col}_diff', f'{col}_raw_draw']
    n_ok += ok
    n_all += N
    print(f'{col}: {ok} of {N} cells reproduced (seed {seed}, stream positions {pos}-{pos + N - 1}, '
          f'{int((raw < lo).sum())} draws held at the lower bound {lo:g})')

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, head)
    w.writeheader()
    w.writerows(out)
print(f'\n{n_ok} of {n_all} cells reproduced at the printed precision.')
sys.exit(0 if n_ok == n_all else 1)
