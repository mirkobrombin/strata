import subprocess
import sys
from pathlib import Path


def rgb(name):
    frame = Path(sys.argv[1]) / (name + ".png")
    return subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", frame,
                                    "-vf", "crop=960:540:160:90,scale=240:135",
                                    "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])


def difference(a, b):
    return sum(abs(x-y) for x, y in zip(a, b)) / len(a)


start, unlocked, loaded, invalid = map(rgb, ("start", "unlocked", "loaded", "invalid"))
change = difference(start, loaded)
resume = difference(unlocked, loaded)
error = difference(loaded, invalid)
print(change, resume, error)
assert change > 20 and resume < change * .7 and error < 2
