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
    assert len(data) == 1920*1080*3 and 20 < sum(data)/len(data) < 225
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

filtered = intervals("filter", 64, 82944000)
assert (w/"frame1.png").read_bytes() == (w/"filtered1.png").read_bytes()
edges = [i for i in range(0, len(target)-3, 3) if abs(target[i]-target[i+3]) >= 40 and i//3 % 1920 != 1919]
assert len(edges) > 5000
for n, spp in [(2, 8), (3, 64)]:
    raw = frame("frame"+str(n))
    clean = frame("filtered"+str(n))
    error = distance(clean, target)
    before, after = [sum(abs(target[i]-data[i]) for i in edges)/len(edges) for data in (raw, clean)]
    print(spp, error, "edge pixels", len(edges), before, after)
    filtered[str(spp)] = dict(raw_mae=errors[n-1], filtered_mae=error,
                              edge_count=len(edges), raw_edge_mae=before, filtered_edge_mae=after)
    assert error < errors[n-1] and after <= before
(w/"filter.json").write_text(json.dumps(filtered, indent=2)+"\n")
