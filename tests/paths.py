import json
import statistics
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])


def intervals(name, count, size):
    log = (w/(name+".log")).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
    rows = [line.split() for line in log.splitlines() if line.startswith("DispatchTime ")]
    assert [int(r[2]) for r in rows] == list(range(count))
    assert all(int(r[8]) == size for r in rows)
    ms = [int(r[7])/1e6 for r in rows]
    return dict(gpu_ms=ms, warm_median_ms=statistics.median(ms[1:]), total_ms=sum(ms),
                storage_bytes=size)


def frame(name):
    data = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", w/(name+".png"),
                                    "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    assert len(data) == 1920*1080*3 and 20 < statistics.mean(data) < 225
    return data


def distance(image, target):
    return sum(abs(a-b) for a, b in zip(image, target))/len(target)


report = intervals("path", 256, 58060800)
target = frame("frame4")
assert target.count(255) < len(target)*.025
errors = [distance(frame("frame"+str(n)), target) for n in (1, 2, 3)]
assert errors[0] > errors[1] > errors[2] > 0
report["rgb_mae_to_256"] = dict(zip(("1", "8", "64"), errors))
print(report["total_ms"], report["warm_median_ms"], errors)
(w/"path.json").write_text(json.dumps(report, indent=2)+"\n")
