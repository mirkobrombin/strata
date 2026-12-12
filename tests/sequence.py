import hashlib
import json
import os
import struct
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
clip = Path("templates/cinema/azure.sequence")
env = dict(os.environ, STRATA_SEQUENCE=str(clip), VK_LOADER_DEBUG="layer,error")
env.pop("STRATA_FRAME", None)
command = [w/"devices","--sequence"]
frames = []
with (w/"preview.log").open("w") as log:
    with subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=log) as render:
        with subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s","960x480",
                               "-framerate","24","-i","-","-c:v","libvpx-vp9","-deadline","realtime",
                               "-threads","2","-cpu-used","4","-crf","15","-b:v","0","-pix_fmt","yuv420p",
                               w/"preview.webm"], stdin=subprocess.PIPE) as encode:
            for i in range(96):
                image = render.stdout.read(960*480*4)
                assert len(image) == 960*480*4, i
                frames.append(hashlib.sha256(image).hexdigest())
                encode.stdin.write(image)
            assert not render.stdout.read(1)
        assert encode.returncode == 0
    assert render.returncode == 0
    assert len(set(frames)) >= 94
    indices = [95,24,71,0,47,23,48,72]
    for i in indices:
        img = subprocess.check_output(command, env=dict(env, STRATA_FRAME=str(i)), stderr=log)
        assert hashlib.sha256(img).hexdigest() == frames[i], i
    for bad in ["-1","96","1.7"]:
        p = subprocess.run(command, env=dict(env, STRATA_FRAME=bad), stdout=subprocess.PIPE, stderr=log)
        assert p.returncode and not p.stdout
log = (w/"preview.log").read_text()
assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
audio = [w/"headless","--automate",clip]
sample = struct.pack("<hh", 32767, -32768)
pcm = subprocess.check_output(audio, input=sample*192000)
assert len(pcm) == 768000
assert pcm[:4] == bytes(4) and pcm[-8000:] == bytes(8000)
assert pcm[80000:640000] == sample*140000
assert subprocess.run(audio, input=sample, stdout=subprocess.DEVNULL).returncode
report = dict(frames=len(frames),distinct=len(set(frames)),matched_seeks=indices,stereo_frames=len(pcm)//4)
(w/"sequence.json").write_text(json.dumps(report,indent=2)+"\n")
print(report)
