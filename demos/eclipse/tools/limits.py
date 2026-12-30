"""Compares the edges of the band with the northern and southern limits of NASA.

limits.py TABLE.html BAND.csv: TABLE.html is the page SE2027Aug02Tpath.html of eclipse.gsfc.nasa.gov, BAND.csv the file that the page saves.
The table has a delta T of 71.7 s. The shadow falls at the same time on places that lie 15.041 seconds of arc for each second further east."""
import csv
import math
import re
import sys

text = re.sub("<[^>]*>", "", open(sys.argv[1], errors="replace").read())
angle = lambda d, m, s: (float(d) + float(m) / 60) * (-1 if s in "SW" else 1)
shift = (71.7 - 69.26) * 15.041 / 3600
rows = list(csv.DictReader(line for line in open(sys.argv[2]) if not line.startswith("#")))


def flat(north, east, around):
    return east * math.cos(math.radians(around)) * 111.32, north * 110.95


def distance(point, line):
    best = 1e9
    x, y = flat(*point, point[0])
    for (a, b), (c, d) in zip(line, line[1:]):
        (ax, ay), (cx, cy) = flat(a, b, point[0]), flat(c, d, point[0])
        long = (cx - ax) ** 2 + (cy - ay) ** 2
        t = max(0, min(1, ((x - ax) * (cx - ax) + (y - ay) * (cy - ay)) / long)) if long else 0
        best = min(best, math.hypot(x - ax - t * (cx - ax), y - ay - t * (cy - ay)))
    return best


for name, side, first in (("northern limit", "left", 0), ("southern limit", "right", 1), ("central line", "middle", 2)):
    line = [(float(r[side + "_north"]), float(r[side + "_east"])) for r in rows]
    found = []
    for row in text.splitlines():
        if re.match(r"\s*\d\d:\d\d ", row):
            places = re.findall(r"(\d+) ([\d.]+)([NS]) (\d+) ([\d.]+)([EW])", row)
            if len(places) == 3:
                p = places[first]
                found.append(distance((angle(*p[:3]), angle(*p[3:]) - shift), line))
    print(f"{name}: {len(found)} places, mean {sum(found) / len(found):.2f} km, at most {max(found):.2f} km")
