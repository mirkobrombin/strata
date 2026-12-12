from pathlib import Path
import collections
import statistics
import subprocess
import sys


def gate(name):
    frame = Path(sys.argv[1]) / (name + ".png")
    data = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", frame,
                                    "-vf", "crop=960:100:160:140", "-pix_fmt", "rgb24",
                                    "-f", "rawvideo", "-"])
    counts = collections.Counter(i // 3 % 960 for i in range(0, len(data), 3)
                                 if max(data[i:i+3]) < 88)
    door = [x for x, count in counts.items() if count > 55]
    assert 40 <= len(door) < 100, (name, len(door))
    return statistics.median(door)


start, walk, reset = map(gate, ("start", "walk", "reset"))
print(start, walk, reset)
assert abs(start-480) < 4 and walk > start+65 and abs(start-reset) < 2
