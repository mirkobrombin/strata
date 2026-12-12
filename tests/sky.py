import hashlib
import json
import os
import statistics
import subprocess
import sys
from pathlib import Path

w = Path(os.environ["TMPDIR"])
os.environ.update(STRATA_PROFILE="1", VK_INSTANCE_LAYERS="VK_LAYER_KHRONOS_validation",
                  VK_LOADER_DEBUG="layer,error")
size = 1920*1080*4


def run(binary, name):
    log = w / (name + ".log")
    digests = []
    with log.open('wb') as err:
        with subprocess.Popen([binary, "--crossing"], stdout=subprocess.PIPE, stderr=err) as proc:
            for i in range(172):
                frame = proc.stdout.read(size)
                assert len(frame) == size, i
                digests.append(hashlib.sha256(frame).digest())
            assert not proc.stdout.read(1) and proc.wait() == 0
    data = log.read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in data
    assert 'Validation Error' not in data and 'VUID-' not in data and 'ERROR:' not in data
    lines = [line.split() for line in data.splitlines() if line.startswith("DispatchTime ")]
    assert len(lines) == 172
    times = [int(line[7])/1e6 for line in lines]
    metrics = dict(buffer_bytes=int(lines[0][8]), first_ms=times[0],
                   warm_median_ms=statistics.median(times[1:]),
                   terrace_median_ms=statistics.median(times[-20:]),
                   total_ms=sum(times), hashes=[h.hex() for h in digests])
    print(name, metrics["terrace_median_ms"], metrics["total_ms"], flush=True)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba",
                    "-s","1920x1080","-i","-","-frames:v","1",w/(name+".png")],input=frame,check=True)
    return metrics, frame


direct, a = run(sys.argv[1], "analytic")
cached, b = run(sys.argv[2], "lookup")
changed = [i for i in range(172) if direct["hashes"][i] != cached["hashes"][i]]
errors = [abs(x-y) for x, y in zip(a,b)]
result = dict(direct=direct,cached=cached,changed=changed,
              final_rgb_mae=sum(errors)/(1920*1080*3), max_channel_error=max(errors))
(w/"sky.json").write_text(json.dumps(result,indent=2)+"\n")
print("Changed", len(changed), changed[:4], result["final_rgb_mae"], max(errors))
assert direct["hashes"][:50] == cached["hashes"][:50]
assert result["final_rgb_mae"] < 1.0
