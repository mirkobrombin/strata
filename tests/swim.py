import json
import math
import os
from pathlib import Path
from surface import decode

raw = (Path(os.environ["TMPDIR"]) / "ray.bvh").read_bytes()
assert len(raw) == 96 * 67560
frames = [decode(raw, f) for f in range(96)]
peak = max(math.dist(frame[p], frames[i-1][p]) for i, frame in enumerate(frames) for p in frame)
seam = max(math.dist(frames[0][p], frames[-1][p]) for p in frames[0])
inner = [f[11, 6][1] - f[8, 6][1] for f in frames[:48]]
outer = [f[16, 6][1] - f[8, 6][1] for f in frames[:48]]
lag = outer.index(max(outer)) - inner.index(max(inner))
print(json.dumps(dict(max_step_m=peak, loop_step_m=seam, wing_travel_m=max(outer)-min(outer),
                      wing_peak_delay_frames=lag), indent=2))
assert peak < 0.25 and seam < 0.25
assert max(outer)-min(outer) > 1 and 0 < lag < 12
