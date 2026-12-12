import json
import math
import statistics
import struct
import sys
from pathlib import Path

tile = Path(sys.argv[1]).read_bytes()
assert len(tile) == 1025*1025*2
old = []
new = []
for i in range(1025):
    z = i-512
    row = struct.unpack_from("<1025H", tile, 2050*i)
    x = sum((row[k]>>11) << (5*k) for k in range(4))/1024-512
    assert abs(x-(65*math.sin(z/118)+60+5*math.sin(z/42))) <= 1/2048
    road = 21+5*math.sin(z/92)+1.5*math.sin(z/39)
    h = row[round(x)+512]/320
    assert abs(h-road) <= 1/640
    old.append(round(road*10)/10-road)
    new.append(h-road)


def metrics(residual):
    curvature = [a-2*b+c for a,b,c in zip(residual,residual[1:],residual[2:])]
    return dict(max_mm=1000*max(map(abs,residual)), rms_mm=1000*math.sqrt(statistics.mean(x*x for x in residual)),
                bend_rms_mm=1000*math.sqrt(statistics.mean(x*x for x in curvature)))


report = dict(rows=len(new), decimeters=metrics(old), current=metrics(new))
assert report["current"]["bend_rms_mm"] < report["decimeters"]["bend_rms_mm"]/25
print(json.dumps(report,indent=2))
