"""Writes orbit/src/bodies.fn from the answers of JPL Horizons and SBDB in a folder.

bodies.py FOLDER: state.*.txt (Horizons), gm_de440.tpc and header.441 (JPL), sbdb.json (SBDB).
"""
import json, os, re, sys

folder = sys.argv[1]
names = {"10": "Sun", "199": "Mercury", "299": "Venus", "399": "Earth", "301": "Moon", "4": "Mars", "5": "Jupiter",
         "6": "Saturn", "7": "Uranus", "8": "Neptune", "9": "Pluto"}
rocks = {"1": "Ceres", "2": "Pallas", "3": "Juno", "4": "Vesta", "7": "Iris", "10": "Hygiea", "15": "Eunomia",
         "16": "Psyche", "31": "Euphrosyne", "52": "Europa", "65": "Cybele", "87": "Sylvia", "88": "Thisbe",
         "107": "Camilla", "511": "Davida", "704": "Interamnia"}


def read(name):
    with open(os.path.join(folder, name)) as file:
        return file.read()


def state(name):
    fields = read(f"state.{name}.txt").split("$$SOE")[1].split("$$EOE")[0].split(",")
    assert float(fields[0]) == 2459215.5
    return [float(x) for x in fields[2:8]]


groups = read("header.441").split("GROUP")
constants = dict(zip(groups[3].split()[2:], (float(x.replace("D", "e")) for x in groups[4].split()[2:])))
scale = constants["AU"]**3 / 86400.0**2
masses = {"10": constants["GMS"] * scale, "399": constants["GMB"] * scale * constants["EMRAT"] / (1 + constants["EMRAT"]),
          "301": constants["GMB"] * scale / (1 + constants["EMRAT"])}
for key, name in (("199", "GM1"), ("299", "GM2"), ("4", "GM4"), ("5", "GM5"), ("6", "GM6"), ("7", "GM7"), ("8", "GM8"), ("9", "GM9")):
    masses[key] = constants[name] * scale
out = ["package strata.orbit", "", "// Written by tools/bodies.py from JPL Horizons, DE441 and solution 220 of Apophis.", ""]


def table(name, note, rows):
    out.append(f"// {note}")
    out.append(f"fn {name}() [{sum(len(r) for _, r in rows)}]f64 {{")
    out.append("    [")
    for i, (label, row) in enumerate(rows):
        out.append(f"        // {label}")
        for k in range(0, len(row), 3):
            last = i == len(rows) - 1 and k + 3 >= len(row)
            out.append("        " + ", ".join(repr(v) for v in row[k:k + 3]) + ("" if last else ","))
    out.extend(["    ]", "}", ""])


table("masses", "The constant of gravity times the mass, in km^3/s^2.",
      [(n, [masses[k]]) for k, n in names.items()] + [(n, [constants[f"MA{int(k):04d}"] * scale]) for k, n in rocks.items()])
table("starts", "Place in km and speed in km/s on 1 January 2021 (JD 2459215.5 TDB), ICRF axes, from the barycentre.",
      [(n, state(k)) for k, n in names.items()] + [(n, state(k + "a")) for k, n in rocks.items()])
table("apophisStart", "Apophis at the same time.", [("Apophis", state("99942a"))])
answer = json.loads(read("sbdb.json"))["orbit"]
cloud = answer["covariance"]
assert cloud["epoch"] == "2459215.5" and cloud["labels"] == ["e", "q", "tp", "node", "peri", "i", "A1", "A2"]
values = [float(e["value"]) for e in cloud["elements"]] + [0.0] * 2
for p in answer["model_pars"]:
    if p["name"] in ("A1", "A2"):
        values[6 + (p["name"] == "A2")] = float(p["value"])
order = [cloud["elements"][i]["name"] for i in range(6)]
assert order == ["e", "q", "tp", "om", "w", "i"], order
table("elements", "e, q (au), time of perihelion (JD), node, argument, inclination (degrees), A1, A2 (au/day^2).", [("Apophis", values)])
table("spread", "How these eight vary together.", [(n, [float(x) for x in r]) for n, r in zip(cloud["labels"], cloud["data"])])
for name, note, key in (("lightSpeed", "km/s", "CLIGHT"), ("unitLength", "The astronomical unit in km.", "AU"), ("earthFlattening", "J2 of the Earth.", "J2E"),
                        ("earthPear", "J3 of the Earth.", "J3E"), ("earthFourth", "J4 of the Earth.", "J4E"),
                        ("earthRadius", "km", "RE"), ("moonFlattening", "J2 of the Moon.", "J2M"), ("moonLength", "C22 of the Moon: it is longer toward the Earth.", "C22M"),
                        ("moonRadius", "km", "AM"), ("sunFlattening", "J2 of the Sun.", "J2SUN"), ("sunRadius", "km", "ASUN")):
    out.extend([f"// {note}", f"const {name} f64 = {constants[key]!r}", ""])
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../orbit/src/bodies.fn"), "w") as file:
    file.write("\n".join(out).rstrip("\n") + "\n")
