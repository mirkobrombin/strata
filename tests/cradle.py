import subprocess
import sys

frame = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1],
                                 "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"])
assert len(frame) == 960 * 540
for start, slope in ((564, 0), (396, -4 / 3)):
    rows = 0
    for y in range(35, 122):
        x = round(start + slope * (y - 14.5))
        i = y * 960 + x
        if min(frame[i-3:i+4]) + 35 < min(frame[i-12], frame[i+12]):
            rows += 1
    assert rows >= 80, (start, rows)
print("Both rods visible above the pendulums")
