import subprocess
import sys

raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1],
                               "-s", "320x180", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
cyan = coral = pink = 0
for r, g, b in zip(raw[0::3], raw[1::3], raw[2::3]):
    cyan += r < 100 and g > 170 and b > 175
    coral += r > 190 and g < 150 and b < 130
    pink += r > 170 and g < 85 and b > 175
assert min(cyan, coral, pink) >= 20, (cyan, coral, pink)
