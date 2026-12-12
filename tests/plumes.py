import json
import os
import statistics
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
frames = [subprocess.check_output(["ffmpeg", "-v", "error", "-i", w/f"spray{i}.png",
                                  "-f", "rawvideo", "-pix_fmt", "rgba", "-"]) for i in range(4)]
effects = []
for frame in frames[1:]:
    changes = [i//4 for i in range(0,len(frame),4) if frames[0][i:i+3] != frame[i:i+3]]
    assert len(changes) > 4000 and min(changes) > 540*1920
    effects.append(dict(pixels=len(changes), mean_x=statistics.mean(p%1920 for p in changes)))
assert effects[0]["mean_x"] < 900 and effects[1]["mean_x"] > 1020
assert effects[2]["pixels"] > max(x["pixels"] for x in effects[:2])
log = (w/"spray.log").read_text()
assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
gpu = [int(s.split()[7])/1e6 for s in log.splitlines() if s.startswith("DispatchTime ")]
decoded = subprocess.check_output(["ffmpeg", "-v", "error", "-i", w/"spray.webm", "-f", "framemd5", "-"])
digests = {line.split(b",")[-1] for line in decoded.splitlines() if not line.startswith(b"#")}
assert len(gpu) == 79 and len(digests) == 72
report = dict(controls=effects, frames=72, gpu_ms_median=statistics.median(gpu[7:]),
              gpu_ms_p95=sorted(gpu[7:])[68], dispatch_ms=gpu)
print(effects, report["gpu_ms_median"])
(w/"spray.json").write_text(json.dumps(report,indent=2)+"\n")
