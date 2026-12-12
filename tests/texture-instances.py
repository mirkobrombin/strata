import hashlib
import json
import os
import statistics
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
frames = 48
size = 960*540*4
report = {}
for key in ["enamel", "glaze"]:
    log = (w/(key+".log")).read_text()
    assert "Insert instance layer \"VK_LAYER_KHRONOS_validation\"" in log
    assert not any(word in log for word in ("VUID-", "Validation Error", "ERROR:"))
    times = [line.split() for line in log.splitlines() if line.startswith("DispatchTime ")]
    assert len(times) == frames
    storage = size + 560 + (w/(key+".bvh")).stat().st_size - 8
    assert all(int(row[-1]) == storage for row in times)
    report[key] = dict(storage_bytes=storage, median_ms=statistics.median(int(row[-2]) for row in times)/1e6)

hashes = set()
changes = []
with (w/"enamel.raw").open("rb") as a, (w/"glaze.raw").open("rb") as b:
    for frame in range(frames):
        x, y = a.read(size), b.read(size)
        assert len(x) == len(y) == size and x[:3840] == y[:3840]
        hashes.add(hashlib.sha256(x).digest())
        quarters = [0]*4
        for i, (r, s) in enumerate(zip(x[::4], y[::4])):
            if abs(r-s) > 8:
                quarters[i%960//240] += 1
        assert min(quarters) > 100, (frame, quarters)
        changes.append(quarters)
    assert not a.read(1) and not b.read(1)
assert len(hashes) == frames
report["red_delta_over_8_per_quarter"] = changes
(w/"instances.json").write_text(json.dumps(report, indent=2)+"\n")
print("Minimum per quarter:", [min(q) for q in zip(*changes)])
subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s","960x540",
                "-framerate","24","-i",w/"enamel.raw","-c:v","libvpx-vp9","-deadline","good",
                "-threads","2","-cpu-used","3","-crf","15","-b:v","0","-pix_fmt","yuv420p",
                w/"instances.webm"], check=True)
decoded = subprocess.check_output(["ffmpeg","-v","error","-i",w/"instances.webm","-f","framemd5","-"])
assert len({line.split(b",")[-1] for line in decoded.splitlines() if line.startswith(b"0,")}) == frames
