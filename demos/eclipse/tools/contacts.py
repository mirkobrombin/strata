"""The contacts of an eclipse at towns, from where JPL Horizons sees the Sun and the Moon there, against the calculated ones.

contacts.py RESULT.csv: RESULT.csv is the output of `proof eclipse YEAR`. The widths of the Sun and the Moon are those of orbit/src/shadow.fn.
"""
import csv, math, sys, time, urllib.parse, urllib.request

SUN, DEEP, HIGH = 695989.6, 1736.645, 1737.966
TOWNS = {"Mazatlan": (23.2494, -106.4111), "Dallas": (32.7767, -96.797), "Indianapolis": (39.7684, -86.1581), "Cleveland": (41.4993, -81.6944),
         "Montreal": (45.5017, -73.5673), "New York": (40.7128, -74.006), "Cadiz": (36.5271, -6.2886), "Malaga": (36.7213, -4.4214),
         "Tangier": (35.7595, -5.834), "Luxor": (25.6872, 32.6396), "Mecca": (21.4225, 39.8262), "Rome": (41.9028, 12.4964)}
text = open(sys.argv[1]).read()
day = "2024-04-08" if "Dallas" in text else "2027-08-02"
AU = 149597870.7


def table(body, place, begin, end):
    fields = {"format": "text", "COMMAND": f"'{body}'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'", "EPHEM_TYPE": "'OBSERVER'", "CENTER": "'coord@399'",
              "COORD_TYPE": "'GEODETIC'", "SITE_COORD": f"'{place[1]},{place[0]},0'", "START_TIME": f"'{day} {begin}'", "STOP_TIME": f"'{day} {end}'",
              "STEP_SIZE": "'1m'", "QUANTITIES": "'2,20,30'", "ANG_FORMAT": "'DEG'", "EXTRA_PREC": "'YES'", "CSV_FORMAT": "'YES'", "APPARENT": "'AIRLESS'"}
    with urllib.request.urlopen("https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(fields), timeout=60) as answer:
        lines = answer.read().decode().split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    time.sleep(0.5)
    out = []
    for line in lines:
        f = [x.strip() for x in line.split(",")]
        out.append([float(x) for x in f[3:8] if x])
    return out


def clock(text):
    h, m, s = text.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


hm = lambda s: f"{int(s) // 3600:02d}:{int(s) % 3600 // 60:02d}"
rows = csv.DictReader(text[text.index("town,"):].splitlines())
print("town,first_s,second_s,third_s,last_s,totality_s")
for row in rows:
    begin, end = clock(row["partial_from"]) // 60 * 60 - 240, clock(row["partial_until"]) // 60 * 60 + 300
    sun, moon = (table(b, TOWNS[row["town"]], hm(begin), hm(end)) for b in ("10", "301"))

    def state(t):
        """Separation and widths at a time, from a cubic through four rows."""
        x = (t - begin) / 60
        i = min(max(int(x) - 1, 0), len(sun) - 4)
        w = [math.prod((x - i - k) / (j - k) for k in range(4) if k != j) for j in range(4)]
        at = lambda rows, k: sum(w[j] * rows[i + j][k] for j in range(4))
        ds, dm = math.radians(at(sun, 1)), math.radians(at(moon, 1))
        da = math.radians(at(sun, 0) - at(moon, 0))
        apart = 2 * math.asin(math.sqrt(math.sin((ds - dm) / 2) ** 2 + math.cos(ds) * math.cos(dm) * math.sin(da / 2) ** 2))
        return apart, math.asin(SUN / (at(sun, 2) * AU)), math.asin(DEEP / (at(moon, 2) * AU)), math.asin(HIGH / (at(moon, 2) * AU))

    def edge(low, high, whole):
        value = lambda t: (lambda a, s, d, h: a - (d - s) if whole else a - (h + s))(*state(t))
        inside = value(high) < 0
        for _ in range(50):
            middle = (low + high) / 2
            if (value(middle) < 0) == inside:
                high = middle
            else:
                low = middle
        return (low + high) / 2

    middle = clock(row["middle"])
    known = {"partial_from": edge(begin, middle, False), "partial_until": edge(middle, end, False)}
    if row["total_from"]:
        known.update(total_from=edge(middle - 600, middle, True), total_until=edge(middle, middle + 600, True))
    off = {k: clock(row[k]) - v for k, v in known.items()}
    show = lambda k: f"{off[k]:+.2f}" if k in off else ""
    whole = known["total_until"] - known["total_from"] if row["total_from"] else 0
    print(",".join([row["town"], show("partial_from"), show("total_from"), show("total_until"), show("partial_until"), f"{float(row['totality_s']) - whole:+.2f}" if whole else ""]))
