import json
import os
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
report = {}
images = []
for mode in ["reflection-mask", "reflections", "studio-light"]:
    log = (w/(mode+".log")).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
    t = next(line.split() for line in log.splitlines() if line.startswith("DispatchTime "))
    report[mode] = dict(gpu_ms=int(t[7])/1e6, storage_bytes=int(t[8]))
    raw = w/(mode+".raw")
    assert raw.stat().st_size == 8294400
    images.append(raw.read_bytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-s", "1920x1080", "-pix_fmt", "rgba",
                    "-f", "rawvideo", "-i", raw, "-frames:v", "1", w/(mode+".png")], check=True)

mask, on, off = images
hits = changed = floor = outside = 0
for i in range(0, len(on), 4):
    hits += mask[i] > 0
    if on[i:i+3] != off[i:i+3]:
        changed += 1
        floor += i >= 1920*980*4
        outside += mask[i] == 0
report.update(hits=hits, changed=changed, bottom_100_rows=floor, changed_without_hit=outside)
print(report)
assert hits >= changed > 50000 and floor > 5000 and not outside
(w/"reflections.json").write_text(json.dumps(report, indent=2)+"\n")
