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

source.write_bytes(vertices + b"vt 0 0\nvt 1 1\nvt 1 0\nvn 0 2 0\nusemtl Bronze\nf 1/-1/1 2/-2/1 3/-3/1\n")
extended = subprocess.check_output([w / "cook", source])
assert extended[:4] == b"BVH2"
assert struct.unpack_from("<16i", extended, 76) == (65536,0,0,32767,0,65536,65536,0,32767,0,
                                                  0,0,0,32767,0,706819706)
for data in (b"BVH1" + extended[4:], b"BVH2" + leaf[4:]):
    result = subprocess.run([w / "devices", "--mesh"], input=data, stdout=subprocess.PIPE)
    assert result.returncode == 1 and not result.stdout
for record in (b"vn 0 0 0", b"f 1//1 2//1 3//1", b"vt 0 1\nf 1/1 2 3/1", b"f 1/ 2/ 3/"):
    source.write_bytes(vertices + record)
    result = subprocess.run([w / "cook", source], stdout=subprocess.PIPE)
    assert result.returncode == 4 and not result.stdout

tree = (w / "smooth.bvh").read_bytes()
assert tree[:4] == b"BVH2"
materials = {}
i = 8
while i < len(tree):
    span, count = struct.unpack_from("<II", tree, i + 24)
    assert count <= 4 and (not count or span == 8 + 25 * count)
    i += 32 + 36 * count
    for _ in range(count):
        fields = struct.unpack_from("<16i", tree, i)
        for corner in range(0, 15, 5):
            u,v,x,y,z = fields[corner:corner+5]
            assert 0 <= u <= 65536 and 0 <= v <= 65536
            assert 32766**2 <= x*x+y*y+z*z <= 32768**2
        materials[fields[-1]] = materials.get(fields[-1], 0) + 1
        i += 64
assert i == len(tree) and sorted(materials.values()) == [3072,3072]
print("Independent UV and normal indices, two materials, version and malformed index checks passed")
