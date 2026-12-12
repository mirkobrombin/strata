import json
import os
from pathlib import Path
import statistics
import subprocess


w = Path(os.environ["TMPDIR"])
log = (w/"orbit.log").read_text()
assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
assert "VUID-" not in log and "Validation Error" not in log and "ERROR:" not in log
records = [list(map(int, line.split()[1:])) for line in log.splitlines() if line.startswith("DispatchTime ")]
assert len(records) == 72
for i, row in enumerate(records):
    assert row[:4] == [56,i,1920,1080] and row[-1] == 16256016 and row[6] > 0
clip = w/"orbit.webm"
data = subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_streams",
                                "-of","json",clip])
stream, = json.loads(data)["streams"]
assert (stream["width"],stream["height"],stream["r_frame_rate"]) == (1920,1080,"24/1")
checks = subprocess.check_output(["ffmpeg","-v","error","-i",clip,"-f","framemd5","-"],text=True)
frames = [s.split(",")[-1].strip() for s in checks.splitlines() if not s.startswith("#")]
assert len(frames) == len(set(frames)) == 72
out = dict(decoded=len(frames),storage_bytes=records[0][-1],gpu_median_ms=statistics.median(r[6] for r in records)/1e6,
           decoded_md5=frames)
(w/"orbit.json").write_text(json.dumps(out, indent=2)+"\n")
print(len(frames), "unique frames", out["gpu_median_ms"], "ms median")
