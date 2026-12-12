import csv
import math
import sys

with open(sys.argv[1]) as stream:
    samples = [{key: float(value) for key, value in row.items()} for row in csv.DictReader(stream)]
assert len(samples) == 2400
assert all(math.isfinite(v) for row in samples for v in row.values())

def run(wet, pulse):
    rows = [r for r in samples if r["wet"] == wet and r["pulse"] == pulse]
    assert [r["tick"] for r in rows] == list(range(1, 601))
    assert all(r["contacts"] == 4 for r in rows)
    return rows

distances = []
rates = []
for wet in (0, 1):
    rows = run(wet, 0)
    assert all(a["speed"] >= b["speed"] for a, b in zip(rows, rows[1:]))
    stop = next(i for i, r in enumerate(rows) if r["speed"] < 0.01)
    assert stop < 480 and rows[-1]["speed"] == 0
    assert rows[-1]["meters"] - rows[stop]["meters"] < 0.0001
    distances.append(rows[-1]["meters"])
    turn = run(wet, 0.16)
    rate = turn[35]["yawRate"]
    assert 0 < turn[0]["yawRate"] < rate
    assert abs(turn[119]["yawRate"]) < rate * 0.02
    rates.append(rate)
    print(f"wet={wet} stop={distances[-1]:.5f} m at tick {stop+1}, yaw after 300 ms={rate:.5f} rad/s")

assert 13 < distances[0] < 17 and 20 < distances[1] < 25
assert 0.2 < rates[1] < rates[0] < 0.6
