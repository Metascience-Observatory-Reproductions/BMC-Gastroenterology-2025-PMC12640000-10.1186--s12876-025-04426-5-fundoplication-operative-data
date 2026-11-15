"""Transcribe the five supplementary spreadsheets (MOESM1-5) of the article into one CSV.

Usage: python transcribe_xlsx.py <dir with 12876_2025_4426_MOESM*_ESM.xlsx>   (needs openpyxl)
Not needed to run replay.py or checks.py; the transcription is committed as the CSV.
Rows are in the sheets' own order (CSV row i = sheet row i + 1). Columns keep the sheets' names;
"GERD-Q score before the operation" and "Saeed's score before the operation" occur in two sheets
with identical values and are written once.
"""
import csv
import sys
from pathlib import Path

import openpyxl

NAME = 'BMC-Gastroenterology-2025-PMC12640000-10.1186--s12876-025-04426-5-fundoplication-operative-data.csv'
src = Path(sys.argv[1])
cols, head = {}, []
for k in (3, 5, 1, 2, 4):
    ws = openpyxl.load_workbook(src / f'12876_2025_4426_MOESM{k}_ESM.xlsx', data_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    for j, h in enumerate(rows[0]):
        if h in ('Name', 'Group') and h in cols:
            continue
        if h in ("GERD-Q score before the operation", "Saeed's score before the operation") and k in (1, 2):
            continue
        cols[h] = [r[j] for r in rows[1:]]
        head.append(h)
n = len(next(iter(cols.values())))
with open(Path(__file__).with_name(NAME), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['Sheet row'] + head)
    for i in range(n):
        w.writerow([i + 2] + [cols[h][i] for h in head])
print(n, 'rows,', len(head), 'columns')
