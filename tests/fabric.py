import os
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
size = 67560
data = (w / "fabric.bvh").read_bytes()
assert len(data) == 96 * size
assert len({data[i:i+size] for i in range(0, len(data), size)}) == 96
first = data[:size]
bad = first[:32] + bytes(4) + first[36:]
for payload, frames in [(bad, 0), (first[:-1], 0), (first + bad, 1),
                        (first + first[:7], 1), (first + first[:-1], 1)]:
    result = subprocess.run([w / "devices", "--deform"], input=payload,
                            stdout=subprocess.PIPE, timeout=20)
    assert result.returncode == 1 and len(result.stdout) == frames * 960 * 540 * 4
print("Truncated frames and invalid tree spans rejected")
