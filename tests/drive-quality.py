import json
import os
from pathlib import Path
import statistics
import subprocess
import sys

import numpy as np


w = Path(os.environ["TMPDIR"])
raw = (w/"poses.bin").read_bytes()
assert len(raw) == 2103842
terrain = raw[:2101250]
poses = [raw[i:i+18] for i in range(len(terrain),len(raw),18)]
size = 1920*1080*4


def render(indices, compact):
    env = dict(os.environ, STRATA_PERFORMANCE=str(int(compact)), STRATA_PROFILE="1",
               VK_LOADER_DEBUG="layer,error", VK_INSTANCE_LAYERS="VK_LAYER_KHRONOS_validation")
    data = terrain+b"".join(poses[i] for i in indices)
    result = subprocess.run([sys.argv[1], "--resolve"], input=data, capture_output=True, env=env)
    log = result.stderr.decode()
    assert result.returncode == 1 and len(result.stdout) == size*len(indices), log[-700:]
    assert "VUID-" not in log and "Validation Error" not in log and "ERROR:" not in log
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    times = [int(s.split()[7])/1e6 for s in log.splitlines() if s.startswith("DispatchTime ")]
    assert len(times) == len(indices)
    frames = np.frombuffer(result.stdout, dtype=np.uint8).reshape((-1,1080,1920,4))
    return frames, times


def image(name, frame):
    subprocess.run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgba","-s","1920x1080",
                    "-i","-","-frames:v","1","-y",w/name], input=frame.tobytes(), check=True)


def difference(a, b):
    diff = np.abs(a[:,:,:3].astype(np.int16)-b[:,:,:3])
    return {"rgb_mae":float(diff.mean()), "p95":float(np.percentile(diff,95)),
            "over_32":int(np.count_nonzero(diff>32))}


result = {}
for compact in (False,True):
    label = "performance" if compact else "quality"
    frames, times = render(list(range(48,72))+[143], compact)
    cold, _ = render([143], compact)
    assert np.array_equal(frames[-1],cold[0])
    assert np.all(frames[:,:,:,3]==255)
    measured = sorted(times[4:-1])
    result[label] = {"gpu_median_ms":statistics.median(measured),
                     "gpu_p95_ms":measured[18], "warm_ms":times[4:-1]}
    image(label+".png",frames[-2])
    if not compact:
        reference = frames[-2].copy()
    else:
        result["frame"] = difference(frames[-2], reference)
        result["coupe"] = difference(frames[-2,540:1000,720:1200], reference[540:1000,720:1200])
        assert np.array_equal(frames[-2,874:896,918:1002], reference[874:896,918:1002])
    del frames
(w/"drive-quality.json").write_text(json.dumps(result, indent=2)+"\n")
print(result)
