"""Compares drawn orbits with the covariance of JPL, turned into places and speeds without strata.orbit.

Usage: tools/spread.py SBDB.json ORBITS.txt, where the first file is the answer of
https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=99942&cov=mat&phys-par=false&full-prec=true and the second the output of `proof orbits 40000 2027`."""
import json
import sys

import numpy as np
from numpy import cos, sin, sqrt

long = np.longdouble
SUN, AU, DEGREE = long("132712440041.27942"), long("149597870.7"), 4 * np.arctan(long(1)) / 180
ORDER = ["e", "q", "tp", "om", "w", "i"]


def state(elements):
    """Place and speed around the Sun on 1 January 2021 in the axes of the equator."""
    e, q, tp, om, w, i = elements[:6]
    om, w, i = om * DEGREE, w * DEGREE, i * DEGREE
    a = q / (1 - e) * AU
    n = sqrt(SUN / a**3)
    mean = n * (long("2459215.5") - tp) * 86400
    E = mean
    for _ in range(60):
        E -= (E - e * sin(E) - mean) / (1 - e * cos(E))
    x, y, fast = a * (cos(E) - e), a * sqrt(1 - e * e) * sin(E), n * a / (1 - e * cos(E))
    vx, vy = -fast * sin(E), fast * sqrt(1 - e * e) * cos(E)
    ahead = [cos(om) * cos(w) - sin(om) * sin(w) * cos(i), sin(om) * cos(w) + cos(om) * sin(w) * cos(i), sin(w) * sin(i)]
    side = [-cos(om) * sin(w) - sin(om) * cos(w) * cos(i), -sin(om) * sin(w) + cos(om) * cos(w) * cos(i), cos(w) * sin(i)]
    tilt = long("84381.448") / 3600 * DEGREE
    both = []
    for along, across in ((x, y), (vx, vy)):
        p = [ahead[k] * along + side[k] * across for k in range(3)]
        both += [p[0], cos(tilt) * p[1] - sin(tilt) * p[2], sin(tilt) * p[1] + cos(tilt) * p[2]]
    return both


given = json.load(open(sys.argv[1]))["orbit"]["covariance"]
values = [long(0)] * 6
for element in given["elements"]:
    if element["name"] in ORDER:
        values[ORDER.index(element["name"])] = long(element["value"])
slopes = np.zeros((8, 8))
for k in range(6):
    up, down = list(values), list(values)
    up[k] += long(10) ** -7
    down[k] -= long(10) ** -7
    slopes[:6, k] = [float(v) for v in (np.array(state(up)) - np.array(state(down))) / (2 * long(10) ** -7)]
slopes[6, 6] = slopes[7, 7] = 1
wanted = slopes @ np.array([[float(v) for v in row] for row in given["data"]]) @ slopes.T
drawn = np.loadtxt(sys.argv[2])
off = drawn[1:] - drawn[0]
found = off.T @ off / len(off)
a, b = sqrt(np.diag(wanted)), sqrt(np.diag(found))
print("orbits", len(off))
print("deviation of the drawn orbits, divided by that of the covariance:", np.round(b / a, 4))
print("largest difference of a correlation:", round(np.abs(found / np.outer(b, b) - wanted / np.outer(a, a)).max(), 4))
