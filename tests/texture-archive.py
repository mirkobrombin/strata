import os
import struct
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
direct = memoryview((w/"enamel.bvh").read_bytes())[8:].cast("i")
raw = (w/"enamel.cl").read_bytes()
tree = memoryview(raw)[8:].cast("i")
root = tree[0]+1
table = root+tree[root+6]
assert raw[:4] == b"BVH5" and tree[table:] == direct[direct[6]:]
node = next(root+x for x in tree[1:root] if tree[root+x+9] > 12)


def material(start):
    while not tree[start+7]:
        start += 8
    return start+8+tree[start+7]*9+15


proxy = material(node+12)
full = material(node+tree[node+9])
assert tree[proxy] < tree[table] and tree[full] < tree[table]
cases = []
for slot, value in [(proxy, -1), (full, tree[table]), (table+2, 1),
                    (table, 0), (root+6, 2147483647), (0, len(tree))]:
    invalid = bytearray(raw)
    struct.pack_into("<i", invalid, 8+slot*4, value)
    cases.append(invalid)
cases.append(raw[:4]+struct.pack("<I", len(tree)-1)+raw[8:-4])
cases.extend([b"BVH3"+raw[4:], b"BVH4"+raw[4:]])
for mode in ["--adaptive", "--stream-stats"]:
    for index, blob in enumerate(cases):
        proc = subprocess.run([w/"devices", mode], input=blob, capture_output=True, timeout=15)
        assert proc.returncode == 1 and not proc.stdout, (mode, index)
        assert b"VUID-" not in proc.stderr and b"Validation Error" not in proc.stderr
print("Direct and clustered material data match.", 2*len(cases), "invalid loads rejected")
