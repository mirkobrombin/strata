"""Writes src/land.fn: which of 14000 even places on the globe are land. Usage: land.py ne_110m_land.geojson

The map is Natural Earth 1:110m, in the public domain."""
import json, math, os, sys

COUNT = 14000
rings = []
for part in json.load(open(sys.argv[1]))["features"]:
    shape = part["geometry"]
    for polygon in ([shape["coordinates"]] if shape["type"] == "Polygon" else shape["coordinates"]):
        rings.extend(polygon)


def land(x, y):
    inside = False
    for ring in rings:
        for (ax, ay), (bx, by) in zip(ring, ring[1:]):
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                inside = not inside
    return inside


bits = []
for i in range(COUNT):
    z = 1 - (2 * i + 1) / COUNT
    turn = i * 0.6180339887498949 % 1
    bits.append(land(turn * 360 - 180, math.degrees(math.asin(z))))
words = "".join(format(sum(bits[i + k] << k for k in range(4)), "x") for i in range(0, COUNT, 4))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../src/land.fn"), "w") as file:
    file.write("package strata.apophis\n\n// Written by tools/land.py from Natural Earth: place after place, whether it is land.\n"
               f"const landWords String = \"{words}\"\n")
print(sum(bits), "of", COUNT)
