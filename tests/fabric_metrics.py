import hashlib
import json
import math
import os
import platform
import struct
import subprocess
import time
from pathlib import Path

w = Path(os.environ["TMPDIR"])
raw = (w / "fabric.bvh").read_bytes()
runs = []
for _ in range(5):
    start = time.perf_counter_ns()
    result = subprocess.check_output([w / "headless", "--fabric"])
    runs.append((time.perf_counter_ns() - start) / 1e6)
    assert result == raw
assert len(raw) == 96 * 67560
peak = drift = 0
minimum = math.inf
pins = {}
for frame in range(96):
    t = (frame * 5 + 4) / 120
    center = (0.52 * math.sin(2.5 * t), 1.3, 0.35 + 0.48 * math.cos(3 * t))
    start = frame * 67560
    words = struct.unpack_from("<16888i", raw, start + 8)
    grid = {}
    i = 0
    while i < len(words):
        count = words[i + 7]
        assert count in (0, 2)
        i += 8
        if not count:
            continue
        for j in range(6):
            pos = tuple(v / 4096 for v in words[i+3*j:i+3*j+3])
            offset = i + 18 + j * 5 + j // 3
            uv = tuple(v // 4096 for v in words[offset:offset+2])
            assert grid.setdefault(uv, pos) == pos
        i += 50
    assert len(grid) == 289
    for (x, y), pos in grid.items():
        minimum = min(minimum, math.dist(pos, center))
        if y == 0 and x % 4 == 0:
            drift = max(drift, math.dist(pos, pins.setdefault(x, pos)))
        for key in ((x + 1, y), (x, y + 1)):
            if key in grid:
                peak = max(peak, math.dist(pos, grid[key]))
assert drift == 0 and minimum > 0.4697 and peak < 0.2
print(json.dumps(dict(system=platform.machine(), stream_sha256=hashlib.sha256(raw).hexdigest(),
                      sampled_frames=96, ticks=480, rest_edge_m=0.125, max_edge_m=peak,
                      max_pin_drift_m=drift, min_center_distance_m=minimum,
                      process_and_geometry_ms=runs), indent=2))
