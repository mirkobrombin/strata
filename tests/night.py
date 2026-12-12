import os
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
image = subprocess.check_output(["ffmpeg", "-v", "error", "-i", w/"road5.png", "-f", "rawvideo",
                                 "-pix_fmt", "rgb24", "-"])
assert len(image) == 1920*1080*3
for x in range(880,1041):
    offset = (1920*550+x)*3
    column = [image[i:i+3] for i in range(offset,offset+117*1920*3,1920*3)]
    assert min(c[1] for c in column[:20]) > 60
    roof = next(i for i,c in enumerate(column) if c[1] < 35)
    assert 20 < roof < 90
    for i, (red, green, blue) in enumerate(column[roof:], roof):
        assert green < 50 or blue > red, (x, i+550, red, green, blue)
print("Night roof connected across 161 columns")
