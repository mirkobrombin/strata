import json
import os
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
report = {}
frames = {}
for mode in ["focus-ring", "focus-sky", "pinhole"]:
    log = (w/(mode+".log")).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
    stamps = [s.split() for s in log.splitlines() if s.startswith("DispatchTime ")]
    assert len(stamps) == 64
    report[mode] = dict(gpu_ms=sum(int(t[7]) for t in stamps)/1e6, storage_bytes=int(stamps[-1][8]))
    raw = w/(mode+".raw")
    assert raw.stat().st_size == 3*8294400
    with raw.open("rb") as f:
        f.seek(2*8294400)
        frames[mode] = f.read()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-s", "1920x1080", "-pix_fmt", "rgba",
                    "-f", "rawvideo", "-i", "-", "-frames:v", "1", w/(mode+".png")],
                   input=frames[mode], check=True)


def difference(frame, x, y, width, height):
    total = 0
    for row in range(y,y+height):
        a = (1920*row+x)*4
        b = a+width*4
        total += sum(abs(m-n) for m,n in zip(frame[a:b], frames["pinhole"][a:b]))
    return total/(width*height*3)


for mode in ["focus-ring", "focus-sky"]:
    frame = frames[mode]
    report[mode].update(rim_mae=difference(frame, 960, 600, 300, 450),
                        ridge_mae=difference(frame, 0, 255, 660, 200))
print(report)
ring, sky = report["focus-ring"], report["focus-sky"]
assert ring["rim_mae"] < sky["rim_mae"]*.5
assert sky["ridge_mae"] < ring["ridge_mae"]*.5
(w/"lens.json").write_text(json.dumps(report, indent=2)+"\n")
