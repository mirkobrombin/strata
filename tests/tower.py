import csv
import itertools
import json
import math
import statistics
import sys
from pathlib import Path

w = Path(sys.argv[1])
rows = list(csv.reader((w/'collapse.csv').open()))
assert len(rows) == 12*144
worst = 0
for i in range(144):
    balls = []
    for line in rows[i*12:i*12+12]:
        assert int(line[0]) == (i+1)*5
        b = list(map(float, line[1:]))
        assert all(map(math.isfinite, b))
        balls.append(b)
    for a, b in itertools.combinations(balls, 2):
        worst = max(worst, a[3]+b[3]-math.dist(a[:3], b[:3]))
    assert balls[0] == [0, -80, 0, 80]
    if i == 23:
        assert abs(balls[-1][1]-10.5) < .001
    if i == 35:
        assert 9.3 < balls[-1][1] < 9.6
    if i == 59:
        assert balls[-1][1] < 5 and abs(balls[1][0]-4.2) < .001
print('Maximum sampled penetration', worst, 'final top', balls[-1])
assert abs(balls[1][0]+1.4) < .001 and balls[-1][1] < 4
assert max(b[0] for b in balls[2:]) - min(b[0] for b in balls[2:]) > 10
assert worst < .005
if len(sys.argv) == 2:
    log = (w/'tower.log').read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(term in log for term in ('VUID-', 'Validation Error', 'ERROR:'))
    spans = [s.split() for s in log.splitlines() if s.startswith('DispatchTime ')]
    assert [int(r[2]) for r in spans] == list(range(144))
    ms = [int(r[7])/1e6 for r in spans]
    stats = dict(gpu_ms=ms, warm_median_ms=statistics.median(ms[1:]), warm_p95_ms=sorted(ms[1:])[135],
                 peak_sampled_penetration_m=worst, final_top_center=balls[-1][:3])
    (w/'tower.json').write_text(json.dumps(stats, indent=2)+'\n')
