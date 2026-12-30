#!/usr/bin/env python3
# island.py OUTPUT OF known: the errors of the runup around the conical island in three definitions, one line for each case, cell and measure of the runup.
# over_runup: root mean square of the difference over the root mean square of the measured runup.
# rms_range, rms_max: the same difference over the range and over the maximum of the measured runup (NTHMP 2012, formula 1).
# max: the highest computed runup against the highest measured one (NTHMP 2012, formula 2).
import math
import sys

case = cell = None
names, rows = [], []


def end():
    if not rows:
        return
    seen = [row[1] for row in rows]
    for i, name in enumerate(names[2:], 2):
        found = [row[i] for row in rows]
        gap = math.sqrt(sum((a - b) ** 2 for a, b in zip(seen, found)) / len(seen))
        print(f'{case},{cell},{name.removesuffix("_cm")},{gap / math.sqrt(sum(a * a for a in seen) / len(seen)):.3f},{gap / (max(seen) - min(seen)):.3f},{gap / max(seen):.3f},{abs(max(found) - max(seen)) / max(seen):.3f}')
    rows.clear()


print('case,cell_m,runup,over_runup,rms_range,rms_max,max')
for line in open(sys.argv[1]):
    fields = line.strip().split(',')
    if line.startswith('island') and fields[1].startswith('height'):
        end(); case, cell = fields[0][-1], fields[2].split()[-1]
    elif fields[0] == 'angle':
        names = fields
    elif rows is not None and fields[0].replace('.', '').isdigit() and len(fields) == len(names):
        rows.append([float(field) for field in fields])
    else:
        end()
end()
