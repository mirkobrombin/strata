import array
import sys
from pathlib import Path

data = sys.stdin.buffer.read() if sys.argv[1] == "-" else Path(sys.argv[1]).read_bytes()
samples = array.array("h", data)
assert len(samples) == 688000 * 2, len(samples)
peak = max(map(abs, samples))
assert 6000 < peak < 32767, peak
left, right = samples[::2], samples[1::2]
delta = sum(abs(l-r) for l, r in zip(left, right)) / len(left)
assert delta > 100, delta
print("Stereo", len(left), "peak", peak, "mean channel difference", round(delta, 2))
