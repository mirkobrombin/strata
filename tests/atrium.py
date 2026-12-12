import hashlib
import json
import statistics
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])
lines = (w/'af.log').read_text().splitlines()
for name in ['af.log', 'furnace.log']:
    log = (w/name).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert 'VUID-' not in log and 'Validation Error' not in log and 'ERROR:' not in log

timing = [s.split() for s in lines if s.startswith('DispatchTime ')]
assert len(timing) == 64
assert all(t[3:5] == ['1920', '1080'] and int(t[8]) == 37371904 for t in timing)
ms = [int(t[7])/1e6 for t in timing]
print('GPU median', statistics.median(ms[1:]), 'total', sum(ms))


def decode(path):
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', path,
                                   '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
    assert len(raw) == 1920*1080*3
    return raw


def mae(a, b):
    return sum(abs(x-y) for x, y in zip(a, b)) / len(a)


end = decode(w/'s3.png')
a = mae(end, decode(w/'s1.png'))
b = mae(end, decode(w/'s2.png'))
print('MAE to 64 samples', a, b)
assert 0 < b < a
assert end.count(255) < len(end)*.025
metrics = dict(first_to_final_mae=a, eighth_to_final_mae=b, saturated_channels=end.count(255),
               final_rgb_sha256=hashlib.sha256(end).hexdigest())
(w/'convergence.json').write_text(json.dumps(metrics, indent=2)+'\n')
