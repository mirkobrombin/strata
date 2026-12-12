import json
import struct
import sys
from pathlib import Path

values = struct.unpack('<384f', Path(sys.argv[1]).read_bytes())
report = dict(samples_per_cell=2048, cosine=[0.1 + i*.9/7 for i in range(8)],
              roughness=[.05+i*.95/15 for i in range(16)], materials={})
for j, name in enumerate(('dielectric', 'metal', 'water')):
    m = values[128*j:128*(j+1)]
    report['materials'][name] = dict(min=min(m), max=max(m), directional_albedo=m)
    print(name, min(m), max(m), 'normal', m[112])
Path(sys.argv[2]).write_text(json.dumps(report, indent=2)+'\n')
assert all(0 <= v <= 1.001 for v in values)
assert abs(values[128+112] - .92) < .001
