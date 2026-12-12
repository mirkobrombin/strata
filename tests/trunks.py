import math
import struct
import sys
from pathlib import Path

reference = {}
for line in Path(sys.argv[1]).read_text().splitlines():
    cell, side, *params = line.split()
    reference[int(cell), int(side)] = list(map(float, params))
origins = set()
worst = 0.
for i in range(80):
    frame = sys.stdin.buffer.read(960*540*4)
    assert len(frame) == 960*540*4
    first = struct.unpack_from('<f', frame, 8)[0] / 16
    assert first.is_integer() and first % 8 == 0
    origins.add(int(first))
    for j in range(128):
        actual = struct.unpack_from('<4f', frame, j*16)
        expected = reference[int(first)+j//2, j%2]
        assert all(map(math.isfinite, actual))
        assert actual[::2] == tuple(expected[::2]) and actual[3] == expected[3]
        worst = max(worst, abs(actual[1]-expected[1]))
assert not sys.stdin.buffer.read(1) and len(origins) >= 8 and worst < .0001
print(80*128, "trunks", sorted(origins), "max height error", worst)
