import os
import struct
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
source = w / "fixture.obj"
vertices = b"v -1 0 0\r\nv 0 0 1\nv 1 0 0\n"
source.write_bytes(vertices + b"f -3\t-2 -1 # relative")
leaf = subprocess.check_output([w / "cook", source])
assert leaf == struct.pack("<4s18i", b"BVH1", 17, -4096,4096,0,0,0,4096,17,1,
                           -4096,0,0,0,0,4096,4096,0,0)
for face in (b"f 0 2 3", b"f 1 2 4", b"f 1 1 3", b"f 1 2", b"f -4 1 2",
             b"f 1/2 2 3", b"v inf 0 0", b"v 9000 0 1", b"f 1 2 3\nf 1 x 3"):
    source.write_bytes(vertices + face)
    result = subprocess.run([w / "cook", source], stdout=subprocess.PIPE)
    assert result.returncode == 4 and not result.stdout, face

tree = (w / "knot.bvh").read_bytes()
assert tree[:4] == b"BVH1"
assert len(tree) == 8 + 4 * int.from_bytes(tree[4:8], "little")
i = 8
total = 0
while i < len(tree):
    span, count = struct.unpack_from("<II", tree, i + 24)
    assert count <= 4 and span >= 17
    total += count
    i += 32 + 36 * count
assert total == 6144 and i == len(tree)
for data in (tree[:-1], tree + b"!", b"x" + tree[1:], tree[:32] + bytes(4) + tree[36:],
             leaf[:36] + bytes(4) + leaf[40:], leaf[:-4] + b"\xff\xff\xff\x7f"):
    result = subprocess.run([w / "devices", "--mesh"], input=data, stdout=subprocess.PIPE, timeout=10)
    assert result.returncode == 1 and not result.stdout
print(total, "triangles, golden leaf, 9 invalid OBJ and 6 invalid BVH cases passed")
