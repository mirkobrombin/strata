"""Writes where the 27 bodies and Apophis are at a time, from JPL Horizons.

states.py JD FILE: JD is a Julian date in TDB. One row for each body: name, place in km, speed in km/s, from the
barycentre of the solar system, ICRF axes.
"""
import sys, time, urllib.parse, urllib.request

BODIES = [("Sun", "10"), ("Mercury", "199"), ("Venus", "299"), ("Earth", "399"), ("Moon", "301"), ("Mars", "4"), ("Jupiter", "5"),
          ("Saturn", "6"), ("Uranus", "7"), ("Neptune", "8"), ("Pluto", "9")]
BODIES += [(n, n + ";") for n in "1 2 3 4 7 10 15 16 31 52 65 87 88 107 511 704 99942".split()]


def state(body, date):
    fields = {"format": "text", "COMMAND": f"'{body}'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'", "EPHEM_TYPE": "'VECTORS'",
              "CENTER": "'500@0'", "REF_PLANE": "'FRAME'", "OUT_UNITS": "'KM-S'", "VEC_TABLE": "'2'", "CSV_FORMAT": "'YES'",
              "TLIST": f"'{date}'"}
    address = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(fields)
    with urllib.request.urlopen(address, timeout=60) as answer:
        text = answer.read().decode()
    row = text.split("$$SOE")[1].split("$$EOE")[0].split(",")
    assert float(row[0]) == float(date)
    return [x.strip() for x in row[2:8]]


with open(sys.argv[2], "w") as file:
    file.write(f"# JPL Horizons, DE441 and solution 220 of Apophis. JD {sys.argv[1]} TDB, km and km/s, ICRF, barycentre\n")
    file.write(f"JD,{sys.argv[1]}\n")
    for name, body in BODIES:
        file.write(",".join([name] + state(body, sys.argv[1])) + "\n")
        time.sleep(0.5)
