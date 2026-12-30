"""Compares the central line of an eclipse with the table of NASA.

eclipse.py TABLE.html PATH.csv: TABLE.html is the page SE....path.html of eclipse.gsfc.nasa.gov, PATH.csv is the output of
`proof path YEAR DELTAT` with the delta T of that table.
"""
import csv, math, re, sys

text = re.sub("<[^>]*>", "", open(sys.argv[1]).read())
angle = lambda d, m, s: (float(d) + float(m) / 60) * (-1 if s in "SW" else 1)
nasa = {}
for line in text.splitlines():
    m = re.match(r"\s*(\d\d):(\d\d) .*?(\d+) ([\d.]+)([NS]) (\d+) ([\d.]+)([EW])\s+([\d.]+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)m([\d.]+)s\s*$", line)
    if m:
        g = m.groups()
        nasa[int(g[0]) * 60 + int(g[1])] = (angle(*g[2:5]), angle(*g[5:8]), float(g[11]), int(g[12]) * 60 + float(g[13]))
rows = []
for r in csv.DictReader(open(sys.argv[2])):
    t = int(r["ut1_minutes"])
    if t in nasa:
        n = nasa[t]
        north, east = float(r["north"]) - n[0], (float(r["east"]) - n[1]) * math.cos(math.radians(n[0]))
        rows.append((t, math.hypot(north, east) * 111.2, float(r["width_km"]) - n[2], float(r["totality_s"]) - n[3], float(r["sun_height"])))
high = [r for r in rows if r[4] > 20]
for name, some in (("all rows", rows), ("Sun above 20 degrees", high)):
    mean = lambda k: sum(r[k] for r in some) / len(some)
    most = lambda k: max((r[k] for r in some), key=abs)
    print(f"{name}: {len(some)} rows; place {mean(1):.2f} km, at most {most(1):.2f}; width {mean(2):+.2f} km, at most {most(2):+.2f}; totality {mean(3):+.2f} s, at most {most(3):+.2f}")
