#!/usr/bin/env python3
# study.py RECORD.csv COMPUTED.csv...: the error of a computed level as table 2 of MacInnes, Gusman, LeVeque and Tanioka (2013) defines it.
# The root of the sum of the squared differences at 480 times, 15 seconds apart, from just before the arrival on, over the same root for a flat sea.
# The study gives no number for the start. The one here is 15 minutes before the arrival. The range is
# that of all starts from 30 minutes before the arrival to the arrival. The value for a flat sea is within 1 percent of the study.
import csv
import math
import sys

STUDY = {'21401': (3.20, 2.77, 2.03), '21413': (3.94, 2.95, 1.94), '21418': (6.77, 6.04, 4.15), '21419': (2.73, 2.21, 1.73)}
ARRIVAL = {'21401': 61, '21413': 77, '21418': 31, '21419': 78}


def table(path):
    rows = list(csv.reader(line for line in open(path) if line[0] != '#'))
    return {name: [(float(row[0]) * 60, float(row[i])) for row in rows[1:] if row[i] and row[i].lower() != 'nan'] for i, name in enumerate(rows[0]) if i}


def at(series, time):
    low, high = 0, len(series) - 1
    if time <= series[0][0]:
        return series[0][1]
    while high - low > 1:
        middle = (low + high) // 2
        if series[middle][0] <= time:
            low = middle
        else:
            high = middle
    (a, x), (b, y) = series[low], series[high]
    return x + (y - x) * (time - a) / (b - a)


def root(values):
    return math.sqrt(sum(value * value for value in values))


record = table(sys.argv[1])
print('calculation,buoy,flat_sea,flat_sea_geoclaw,error,error_low,error_high,geoclaw,error_shifted,geoclaw_shifted,shift_s')
for path in sys.argv[2:]:
    levels = table(path)
    for buoy, (flat, plain, moved) in STUDY.items():
        found = []
        for start in range((ARRIVAL[buoy] - 30) * 60, ARRIVAL[buoy] * 60 + 1, 300):
            times = [start + 15 * j for j in range(1, 481)]
            seen = [at(record[buoy], time) for time in times]
            whole = root(seen)
            errors = {shift: root([a - at(levels[buoy], time - shift) for a, time in zip(seen, times)]) / whole for shift in range(-900, 901, 15)}
            best = min(errors, key=errors.get)
            found.append((whole, errors[0], errors[best], best))
        middle = found[len(found) // 2]
        name = path.split('/')[-1].replace('.csv', '')
        print(f'{name},{buoy},{middle[0]:.2f},{flat:.2f},{middle[1]:.2f},{min(f[1] for f in found):.2f},{max(f[1] for f in found):.2f},{plain / flat:.2f},{middle[2]:.2f},{moved / flat:.2f},{middle[3]}')
