"""Compares a flight that was calculated without looking with the published one.

blind.py NAME FILE: FILE is what `proof blind` wrote. Prints the approach of the JPL list and of Horizons, and the differences.
"""
import csv, json, math, sys, urllib.parse, urllib.request

name, path = sys.argv[1:3]
row = next(csv.DictReader(open(path)))
date, distance = float(row["jd_tdb"]), float(row["km"])
place = [float(row[k]) for k in ("x_km", "y_km", "z_km")]
AU = 149597870.7


def ask(address, fields):
    with urllib.request.urlopen(address + "?" + urllib.parse.urlencode(fields), timeout=60) as answer:
        return answer.read().decode()


found = json.loads(ask("https://ssd-api.jpl.nasa.gov/cad.api", {"des": name, "date-min": "2017-01-01", "date-max": "2018-01-01", "dist-max": "0.1", "body": "Earth"}))
for line in found["data"]:
    r = dict(zip(found["fields"], line))
    print(f"JPL list: solution {r['orbit_id']}, {r['cd']}, {float(r['dist']) * AU:.3f} km, 3 sigma {float(r['dist_min']) * AU:.3f} to {float(r['dist_max']) * AU:.3f}")

minutes = 40
text = ask("https://ssd.jpl.nasa.gov/api/horizons.api", {
    "format": "text", "COMMAND": f"'{name + ';' if name.isdigit() else 'DES=' + name + ';'}'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'",
    "EPHEM_TYPE": "'VECTORS'", "CENTER": "'500@399'", "REF_PLANE": "'FRAME'", "OUT_UNITS": "'KM-S'", "VEC_TABLE": "'2'", "CSV_FORMAT": "'YES'",
    "START_TIME": f"'JD {date - minutes / 1440:.9f}'", "STOP_TIME": f"'JD {date + minutes / 1440:.9f}'", "STEP_SIZE": f"'{2 * minutes}'"})
rows = [[float(x) for x in l.split(",")[:1] + l.split(",")[2:8]] for l in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]


def between(t):
    """Place of Horizons at a time: a polynomial through places and speeds of six rows, by divided differences."""
    i = min(range(len(rows)), key=lambda k: abs(rows[k][0] - t))
    near = rows[max(0, i - 3):i + 3]
    out = []
    for axis in range(3):
        x, y = [], []
        for r in near:
            s = (r[0] - near[0][0]) * 86400
            x += [s, s]
            y += [(r[1 + axis], r[4 + axis])] * 2
        table = [v[0] for v in y]
        terms = [table[0]]
        level = table
        for k in range(1, len(x)):
            level = [y[j][1] if x[j + k] == x[j] else (level[j + 1] - level[j]) / (x[j + k] - x[j]) for j in range(len(level) - 1)]
            terms.append(level[0])
        s, value = (t - near[0][0]) * 86400, 0.0
        for c, at in zip(reversed(terms), reversed(x)):
            value = value * (s - at) + c
        out.append(value)
    return out


low, high = rows[0][0], rows[-1][0]
for _ in range(200):
    a, b = low + (high - low) / 3, high - (high - low) / 3
    low, high = (low, b) if math.dist(between(a), (0, 0, 0)) < math.dist(between(b), (0, 0, 0)) else (a, high)
best = (low + high) / 2
least = math.dist(between(best), (0, 0, 0))
print(f"Horizons: closest {least:.4f} km at JD {best:.7f} TDB")
print(f"calculated: closest {distance:.4f} km at JD {date:.7f} TDB")
print(f"distance: {(distance - least) * 1000:+.1f} m, time: {(date - best) * 86400:+.4f} s, place at the same time: {math.dist(place, between(date)) * 1000:.1f} m")
