import os
import struct
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
source = (w/"enamel.cl").read_bytes()
tree = memoryview(source)[8:].cast("i")
root = tree[0]+1
table = root+tree[root+6]
images = table+1+2*tree[table]
assert tree[table] == 6 and list(tree[table+2:images:2]) == [0,-1,0,-1,0,-1]


def fixture(second):
    blob = bytearray(source)
    offsets = [0,-1,len(tree)-images,-1,0,-1]
    for i, offset in enumerate(offsets):
        struct.pack_into("<i", blob, 8+(table+2+i*2)*4, offset)
    blob.extend(second)
    struct.pack_into("<I", blob, 4, len(blob)//4-2)
    return blob


white = struct.pack("<5I", 2, 1, 1073741823, 1073741823, 1073741823)
red = struct.pack("<5I", 2, 1, 1023, 1023, 1023)
size = 1920*1080*4


def render(blob, key):
    env = dict(os.environ, STRATA_TILE_PAGES="64", STRATA_TILE_UPLOADS="32",
               STRATA_TILE_REPORT=str(w/(key+".csv")))
    with (w/(key+".log")).open("wb") as log:
        proc = subprocess.run([w/"devices", "--stream-textures"], input=blob,
                              stdout=subprocess.PIPE, stderr=log, env=env, timeout=180)
    assert proc.returncode == 0 and len(proc.stdout) == 9*size
    messages = (w/(key+".log")).read_text()
    assert "VUID-" not in messages and "Validation Error" not in messages
    return proc.stdout


plain = render(fixture(white), "plain")
color = render(fixture(red), "red")
assert (w/"red.csv").read_bytes() == (w/"plain.csv").read_bytes()
for i in range(9):
    start = i*size
    end = start+size
    assert plain[start:end:4] == color[start:end:4]
    assert plain[start+3:end:4] == color[start+3:end:4]
    assert plain[start+1:end:4] != color[start+1:end:4]
    assert plain[start+2:end:4] != color[start+2:end:4]
bad = fixture(white)
struct.pack_into("<i", bad, 8+(table+6)*4, len(tree)-images+1)
proc = subprocess.run([w/"devices","--stream-textures"],input=bad,capture_output=True,timeout=10)
assert proc.returncode == 1 and not proc.stdout
print("Shared paged map preserved, independent 2x1 map changed only green and blue in nine frames")
