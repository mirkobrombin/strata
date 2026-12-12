import os
import json
import statistics
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
size = 1920*1080*4
report = {}


def read(tier, i):
    with (w/(tier+".raw")).open("rb") as f:
        f.seek(size*i)
        return f.read(size)


def delta(a,b):
    return sum(abs(x-y) for x,y in zip(a,b))/(1920*1080*3)


for tier in ("low","off","high","debug"):
    log = (w/(tier+".log")).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
    stamps = [s.split() for s in log.splitlines() if s.startswith("DispatchTime ")]
    assert [int(t[2]) for t in stamps] == list(range(32))
    times = [int(t[7])/1e6 for t in stamps]
    report[tier] = dict(warm_ms=statistics.median(times[1:]), gpu_ms=times, storage_bytes=int(stamps[0][8]))
    assert (w/(tier+".raw")).stat().st_size == 4*size
    for i,phase in [(1,"day"), (3,"sunset")]:
        frame = read(tier,i)
        subprocess.run(["ffmpeg","-v","error","-y","-s","1920x1080","-pix_fmt","rgba","-f","rawvideo",
                        "-i","-","-frames:v","1",w/(tier+"-"+phase+".png")], input=frame, check=True)
        if tier in ("low","off"):
            report[tier][phase+"_mae"] = delta(frame,read("high",i))

assert read("low",0) == read("high",0)
for phase in ["day_mae","sunset_mae"]:
    print(phase, report["off"][phase], report["low"][phase])
    assert 0 < report["low"][phase] < report["off"][phase]
assert delta(read("debug",1),read("debug",3)) > 1.
(w/"probes.json").write_text(json.dumps(report,indent=2)+"\n")
