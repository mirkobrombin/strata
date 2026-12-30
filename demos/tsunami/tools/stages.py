#!/usr/bin/env python3
# stages.py RESULTS/NAME.csv...: the medians over all buoys of each table that compare.py wrote.
import csv
import statistics
import sys
from decimal import ROUND_HALF_UP, Decimal

print('calculation,buoys,arrival_min,crest,error_first_wave,error_3h,error_after_delay')
for path in sys.argv[1:]:
    rows = list(csv.DictReader(line for line in open(path) if line[0] != '#'))
    middle = lambda values: statistics.median(values)
    print(path.split('/')[-1][:-4], len(rows), *(Decimal(f'{value:.6f}').quantize(Decimal('0.01'), ROUND_HALF_UP) for value in (
        middle([float(r['arrival_computed_min']) - float(r['arrival_record_min']) for r in rows]),
        middle([float(r['crest_computed_m']) / float(r['crest_record_m']) for r in rows]),
        middle([float(r['error_first_wave_relative']) for r in rows]),
        middle([float(r['error_3h_relative']) for r in rows]),
        middle([float(r['error_after_delay_relative']) for r in rows]))), sep=',')
