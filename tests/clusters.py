import json
import os
import sys
import struct
import subprocess
from collections import Counter
from pathlib import Path

w = Path(os.environ["TMPDIR"])
textured = sys.argv[1:] == ["enamel"]
raw = (w/("enamel.cl" if textured else "glaze.cl")).read_bytes()
assert raw[:4] == (b"BVH5" if textured else b"BVH3")
a = memoryview(raw)[8:].cast("i")
assert len(a) == struct.unpack_from("<I", raw, 4)[0]
count = a[0]
root = count+1


def boundary(node, size):
    edges = Counter()
    triangles = 0
    end = node + size
    while node < end:
        n = a[node+7]
        node += 8
        triangles += n
        for i in range(n):
            pos = node + i*9
            attr = node + n*9 + i*16
            vertices = [(tuple(a[pos+j*3:pos+j*3+3]), tuple(a[attr+j*5:attr+j*5+5]), a[attr+15])
                        for j in range(3)]
            for j in range(3):
                x, y = vertices[j], vertices[(j+1)%3]
                if edges[y,x]:
                    edges[y,x] -= 1
                else:
                    edges[x,y] += 1
        node += n*25
    assert node == end
    return +edges, triangles


original = reduced = 0
for offset in a[1:root]:
    node = root+offset
    span, tag, error, fine, total, proxy = a[node+6:node+12]
    assert tag == -1 and 1 <= proxy <= total <= 64
    full, n = boundary(node+fine, span-fine)
    assert n == total
    if fine > 12:
        simple, k = boundary(node+12, fine-12)
        assert k == proxy and simple == full, (node, k, proxy, len(simple-full), len(full-simple))
        assert error > 0
    original += total
    reduced += proxy
print("Boundary tests", count, original, reduced)
assert original == 36480 and reduced < original

fine = (w/"fine.raw").read_bytes()
assert len(fine) == 8294400 and fine == (w/"direct.raw").read_bytes()
report = {}
for mode in ("fine", "coarse", "adaptive", "cluster-close", "cluster-stats", "close-stats"):
    log = (w/(mode+".log")).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
    data = (w/(mode+".raw")).read_bytes()
    timing = next(s.split() for s in log.splitlines() if s.startswith("DispatchTime "))
    item = dict(gpu_ms=int(timing[7])/1e6, storage_bytes=int(timing[8]))
    if mode.endswith("stats"):
        groups, n, visible, high, low, culled = struct.unpack_from("<6I", data)
        assert groups == count == high+low+culled and n == original
        if mode == "cluster-stats":
            assert 0 < low < count and reduced < visible < n and culled == 0
        else:
            assert 0 < culled < count and high > 0
        item.update(groups=groups, total=n, visible=visible, high=high, low=low, culled=culled)
    else:
        assert len(data) == len(fine)
        if mode in ("adaptive", "coarse"):
            item["rgb_mae"] = sum(abs(x-y) for x,y in zip(fine, data))/(1920*1080*3)
    report[mode] = item
assert 0 < report["adaptive"]["rgb_mae"] < report["coarse"]["rgb_mae"] < 1

for index, value in [(0, 0), (1, len(a)), (root+6, 8), (root+a[1]+9, 0), (root+a[1]+10, 65)]:
    broken = bytearray(raw)
    struct.pack_into("<I", broken, 8+4*index, value)
    result = subprocess.run([w/"devices", "--adaptive"], input=broken, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=15)
    assert result.returncode == 1 and not result.stdout
(w/"clusters.json").write_text(json.dumps(report, indent=2)+"\n")
