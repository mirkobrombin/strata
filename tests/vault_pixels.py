from pathlib import Path
import statistics
import subprocess
import sys


def gate(name):
    frame = Path(sys.argv[1]) / (name + ".png")
    data = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", frame,
                                    "-vf", "crop=960:100:160:140", "-pix_fmt", "rgb24",
                                    "-f", "rawvideo", "-"])
    door = [i // 3 % 960 for i in range(0, len(data), 3)
            if data[i] < 30 and data[i+1] < 30 and 21 < data[i+2] < 55]
    assert len(door) > 2000, (name, len(door))
    return statistics.median(door)


start, walk, reset = map(gate, ("start", "walk", "reset"))
print(start, walk, reset)
assert abs(start-480) < 4 and walk > start+65 and abs(start-reset) < 2
