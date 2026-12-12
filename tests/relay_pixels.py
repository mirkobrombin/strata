import subprocess
import sys
from pathlib import Path


def position(name):
    path = Path(sys.argv[1]) / (name + ".png")
    data = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", path,
                                    "-vf", "crop=960:44:160:552", "-pix_fmt", "rgb24",
                                    "-f", "rawvideo", "-"])
    centers = [i // 3 % 960 for i in range(0, len(data), 3)
               if data[i] > 240 and data[i+1] > 230 and data[i+2] > 205]
    assert len(centers) >= 70, (name, len(centers))
    centers = [x for x in set(centers) if centers.count(x) >= 8]
    return (min(centers) + max(centers)) / 2


start, moved, invalid, reload = map(position, ("start", "run", "invalid", "reload"))
print(start, moved, invalid, reload)
assert abs(start-60) <= 2 and moved > start+30 and abs(invalid-moved) <= 2
assert abs(reload-220) <= 2 and abs(reload-moved) > 20
if (Path(sys.argv[1])/"unbound.png").exists():
    unbound = position("unbound")
    print("unbound",unbound)
    assert abs(unbound-start) <= 2
