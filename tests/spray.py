import hashlib
import os
import subprocess
import sys
from pathlib import Path

w = Path(os.environ["TMPDIR"])
raw = ["-f", "rawvideo", "-s", "1920x1080", "-pix_fmt", "rgba", "-r", "30", "-i", "-"]
cmd = ["ffmpeg", "-y", "-loglevel", "error", *raw]
controls = []
frames = set()
with subprocess.Popen([*cmd, "-c:v", "libvpx-vp9", "-threads", "2", "-row-mt", "1",
                       "-deadline", "realtime", "-cpu-used", "5", "-crf", "18", "-b:v", "0", "-pix_fmt", "yuv420p",
                       w/"spray.webm"], stdin=subprocess.PIPE) as encoder:
    for i in range(79):
        frame = sys.stdin.buffer.read(8294400)
        assert len(frame) == 8294400, i
        if i < 7:
            controls.append(frame)
            if i < 4:
                subprocess.run([*cmd, "-frames:v", "1", w/f"spray{i}.png"], input=frame, check=True)
        else:
            encoder.stdin.write(frame)
            frames.add(hashlib.sha256(frame).digest())
    assert not sys.stdin.buffer.read(1)
assert encoder.returncode == 0 and len(frames) == 72
assert controls[0] == controls[4] and controls[5] == controls[6]
print("controls passed")
