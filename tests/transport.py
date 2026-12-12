import json
import statistics
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])


def pixels(name):
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", w/(name+".png"),
                                   "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    assert len(raw) == 1920*1080*3
    return raw


def timing(name):
    log = (w/(name+".log")).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
    rows = [line.split() for line in log.splitlines() if line.startswith("DispatchTime ")]
    assert [int(r[2]) for r in rows] == list(range(64))
    ms = [int(r[7])/1e6 for r in rows]
    return dict(gpu_ms=ms, warm_median_ms=statistics.median(ms[1:]), total_ms=sum(ms),
                storage_bytes=int(rows[0][8]))


reference = pixels("reference")
metrics = {"reference": timing("reference")}
for name, frame, log in [("ambient", "ambient", "ambient"), ("cached", "s3", "af")]:
    delta = [abs(x-y) for x, y in zip(reference, pixels(frame))]
    item = timing(log)
    item.update(rgb_mae=sum(delta)/len(delta), max_error=max(delta),
                changed_channels=sum(d != 0 for d in delta))
    print(name, item["warm_median_ms"], item["rgb_mae"], item["max_error"])
    metrics[name] = item
assert 0 < metrics["cached"]["rgb_mae"] < 0.5 < metrics["ambient"]["rgb_mae"]
(w/"transport.json").write_text(json.dumps(metrics, indent=2)+"\n")
