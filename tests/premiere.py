import array
import hashlib
import json
import math
import os
import re
import statistics
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
film = w/"strata-gt.webm"


def profile(name, count, size):
    log = (w/(name+".log")).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
    rows = [line.split() for line in log.splitlines() if line.startswith("DispatchTime ")]
    assert [int(r[2]) for r in rows] == list(range(count))
    assert all(int(r[8]) == size for r in rows)
    ms = [int(r[7])/1e6 for r in rows]
    return dict(median_ms=statistics.median(ms), p95_ms=sorted(ms)[int(count*.95)],
                total_ms=sum(ms), storage_bytes=size)


def soundtrack():
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", film, "-map", "0:a:0",
                                   "-f", "s16le", "-"])
    assert len(pcm) == 1536000*4
    reference = array.array("h", (w/"score.pcm").read_bytes())
    decoded = array.array("h", pcm)
    peak = max(map(abs, decoded))/32768
    assert .35 < peak < .99
    assert decoded[0::2] != decoded[1::2]
    sync = []
    for frame in [84,156,216,288,360,420,660,732]:
        index = frame*4000
        a = reference[index:index+9600:2]
        b = decoded[index:index+9600:2]
        correlation = sum(x*y for x,y in zip(a,b))/math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
        assert correlation > .96, (frame, correlation)
        sync.append(correlation)
    return dict(stereo_frames=len(decoded)//2, peak=peak, cut_correlations=sync)


def footage():
    decoded = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", film, "-an",
                              "-vf", "showinfo,scale=160:80,format=gray", "-fps_mode", "passthrough",
                              "-f", "rawvideo", "-"], capture_output=True, check=True)
    stats = decoded.stderr.decode()
    rows = [line for line in stats.splitlines() if "showinfo" in line and "pts_time:" in line]
    assert len(rows) == 768 and len(decoded.stdout) == 768*12800
    frames = []
    for i, line in enumerate(rows):
        assert "s:2560x1280" in line
        timestamp = float(re.search(r"pts_time:\s*([0-9.]+)", line)[1])
        assert abs(timestamp-i/24) < .01, (i,timestamp)
        frames.append(decoded.stdout[i*12800:(i+1)*12800])
    assert len(set(frames[24:720])) == 696
    for i in [84,156,216,288,360,420]:
        delta = sum(abs(a-b) for a,b in zip(frames[i],frames[i-1]))/12800
        assert delta > 5, (i,delta)
    assert max(frames[0]) < 8 and max(frames[-1]) > 160
    assert sum(frames[-1])/12800 < 8
    return dict(frames=len(rows), distinct=len(set(frames)), duration_seconds=32,
                sha256=hashlib.sha256(film.read_bytes()).hexdigest())


report = dict(prints=profile("prints",8,95846400), movie=profile("premiere",768,42598400),
              audio=soundtrack(), video=footage())
(w/"premiere.json").write_text(json.dumps(report,indent=2)+"\n")
print(report)
