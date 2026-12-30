"""Writes orbit/src/nodes.fn: the places inside a step for the method of order 15, with 50 digits."""
import os
from decimal import Decimal as D, getcontext

getcontext().prec = 60


def legendre(n, x):
    a, b = D(1), x
    for k in range(1, n):
        a, b = b, ((2 * k + 1) * x * b - k * a) / (k + 1)
    return b


def value(x):
    """Zero at the seven places that go with the start of the step."""
    return (legendre(7, x) + legendre(8, x)) / (1 + x)


places, steps = [], 4000
before = D(-1) + D(1) / 10**6
for i in range(1, steps + 1):
    now = D(-1) + D(2 * i) / steps
    low, high = before, now
    if value(low) * value(high) < 0:
        for _ in range(180):
            middle = (low + high) / 2
            low, high = (middle, high) if value(low) * value(middle) > 0 else (low, middle)
        places.append((1 + low) / 2)
    before = now
assert len(places) == 7


def rows(name, note, table):
    text = f"// {note}\nfn {name}() [{sum(len(r) for r in table)}]f64 {{\n    [\n"
    for row in table:
        for i in range(0, len(row), 3):
            text += "        " + ", ".join(repr(float(v)) for v in row[i:i + 3]) + ",\n"
    return text[:-2] + "\n    ]\n}\n\n"


out = "package strata.orbit\n\n// Written by tools/nodes.py.\n\n"
out += rows("nodes", "Where the force is asked for, as parts of a step.", [places])
inverse = [[1 / (places[n] - (D(0) if j == 0 else places[j - 1])) if j <= n else D(0) for j in range(7)]
           for n in range(7)]
out += rows("apart", "Row n: 1 / (node n - node j), where j = 0 is the start of the step.", inverse)
powers, poly = [], [D(0), D(1)]
for n in range(7):
    powers.append([poly[k + 1] if k + 1 < len(poly) else D(0) for k in range(7)])
    poly = [(poly[k - 1] if k else D(0)) - (places[n] * poly[k] if k < len(poly) else D(0)) for k in range(len(poly) + 1)]
out += rows("powers", "Row n: what the difference of order n adds to the seven powers of time.", powers)
out += rows("placeWeights", "Row n: what the seven powers add to the place at node n.",
            [[h**(k + 3) / ((k + 2) * (k + 3)) for k in range(7)] for h in places])
out += rows("speedWeights", "Row n: what the seven powers add to the speed at node n.",
            [[h**(k + 2) / (k + 2) for k in range(7)] for h in places])
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../orbit/src/nodes.fn"), "w") as file:
    file.write(out.rstrip("\n") + "\n")
