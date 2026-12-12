import hashlib
import json
import os
import sys
import struct
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
size = 1920*1080*4
source = (w/("enamel.cl" if sys.argv[1:] == ["enamel"] else "glaze.cl")).read_bytes()
stats = (w/"stream-stats.raw").read_bytes()
assert len(stats) == 9*256
for mode in ("stream-stats", "stream-geometry"):
    log = (w/(mode+".log")).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
    timings = [s.split() for s in log.splitlines() if s.startswith("DispatchTime ")]
    assert len(timings) == 9

keys = "groups total visible high low culled misses resident uploads evictions".split()
rows = []
resident = 0
with (w/"stream-geometry.raw").open("rb") as f:
    for i, t in enumerate(timings):
        frame = f.read(size)
        assert len(frame) == size and int(t[2]) == i
        row = dict(zip(keys, struct.unpack_from("<10I", stats, i*256)))
        row.update(gpu_ms=int(t[7])/1e6, storage_bytes=int(t[8]), sha256=hashlib.sha256(frame).hexdigest())
        assert row["storage_bytes"] < size+len(source)-8
        resident += row["uploads"]-row["evictions"]
        assert row["uploads"] <= 64 and resident == row["resident"] <= 128
        assert row["groups"] == row["high"]+row["low"]+row["culled"] == 846
        assert row["culled"] == (480 if 3 <= i < 6 else 0)
        if i == 0:
            assert frame == (w/"coarse.raw").read_bytes()
        if i in (0, 2, 3, 5):
            ref = (w/("cluster-close.raw" if i >= 3 else "adaptive.raw")).read_bytes()
            row["adaptive_rgb_mae"] = sum(abs(a-b) for a,b in zip(frame,ref))/(1920*1080*3)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-s", "1920x1080", "-pix_fmt", "rgba",
                            "-f", "rawvideo", "-i", "-", "-frames:v", "1", w/f"stream{i}.png"],
                           input=frame, check=True)
        rows.append(row)
    assert not f.read(1)
assert rows[2]["sha256"] == rows[8]["sha256"]
for i in [0, 3]:
    assert rows[i]["misses"] > rows[i+2]["misses"]
    assert rows[i]["adaptive_rgb_mae"] > rows[i+2]["adaptive_rgb_mae"]
    assert rows[i+2]["resident"] == 128
assert rows[4]["evictions"] and rows[7]["evictions"]
for data in [source[:-4], source+b"x", source[:12]+b"\xff"*4+source[16:]]:
    p = subprocess.run([w/"devices", "--stream-stats"], input=data, capture_output=True, timeout=15)
    assert p.returncode == 1 and not p.stdout
(w/"stream.json").write_text(json.dumps(dict(unpacked_storage=size+len(source)-8, frames=rows), indent=2)+"\n")
