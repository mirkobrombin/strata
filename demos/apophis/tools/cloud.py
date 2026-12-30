"""Compares the close approaches of many orbits with the list of JPL.

Usage: tools/cloud.py CLOUD.csv CAD.json, where the first file is the output of `proof cloud 10000 2027` and the second the answer of
https://ssd-api.jpl.nasa.gov/cad.api?des=99942&date-min=2021-01-01&date-max=2100-01-01&dist-max=0.5&fullname=true
Writes a table: day, orbits, middle, deviation, the range of 3 deviations (0.135 % to 99.865 % of the orbits), and what the list has."""
import csv
import json
import sys

import numpy as np

AU = 149597870.7
rows = {}
for row in csv.DictReader(open(sys.argv[1])):
    orbit, date, km = int(float(row["orbit"])), float(row["date"]), float(row["km"])
    rows.setdefault(orbit, []).append((date, km))
orbits = sorted(rows)
print("day,orbits,first_orbit_km,median_km,deviation_km,low_km,high_km,smallest_km,list_km,list_low_km,list_high_km")
for line in json.load(open(sys.argv[2]))["data"]:
    day, middle, low, high = float(line[2]), *(float(v) * AU for v in line[4:7])
    if not 2462000 < day < 2484417:
        continue
    found = {}
    for orbit in orbits:
        near = [km for date, km in rows[orbit] if abs(date - day) < 45]
        if near:
            found[orbit] = min(near)
    km = np.array([found[o] for o in found])
    a, b, c = np.percentile(km, [0.135, 50, 99.865])
    digits = 3 if day < 2462300 else 0
    print(",".join([line[3][:11], str(len(km)), *(f"{v:.{digits}f}" for v in (found[orbits[0]], b, km.std(), a, c, km.min(), middle, low, high))]))
for year, start in ((2036, 2464693.5), (2068, 2476381.5)):
    km = np.array([min([v for d, v in rows[o] if start <= d < start + 366] or [np.inf]) for o in orbits])
    least = f"{km.min():.0f} km" if np.isfinite(km.min()) else "none below 1 au"
    print(f"# closest place of any orbit in {year}: {least}")
after = np.array([min([v for d, v in rows[o] if d > 2462300] or [np.inf]) for o in orbits])
print(f"# closest place of any orbit from May 2029 to December 2089: {after.min():.0f} km")
