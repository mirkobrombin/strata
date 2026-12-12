import csv
import json
import math
import os
import re
import statistics
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
log = (w/"endurance.log").read_text()
assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
gpu = [int(s.split()[7])/1e6 for s in log.splitlines() if s.startswith("DispatchTime ")]
records = list(csv.DictReader((w/"splits.csv").read_text().splitlines()))
assert len(records) == len(gpu) == 134
assert sorted(set(int(r["row"]) for r in records)) == list(range(-3,123))
expected = (w/"far.log").read_text().splitlines()
assert len(expected) == 8
last = 0
uploads = 0
tick = 0
for row in records:
    z = float(row["z"])
    assert int(row["row"]) == math.floor(z/128)
    assert tick < int(row["tick"]) <= 192000
    tick = int(row["tick"])
    assert uploads < int(row["uploads"]) <= 1072
    uploads = int(row["uploads"])
    gate = int(row["gate"])
    if gate != last:
        assert gate == last+1
        match = re.fullmatch(r"gate=(\d+) ticks=(\d+) z=([0-9.]+)", expected[last])
        assert (gate,tick,z) == (int(match[1]),int(match[2]),float(match[3]))
        assert 0 <= z - (gate*2000-295) < .2
        last = gate
assert last == 8 and uploads >= 1065
assert (w/"far.save").read_text() == f"strata.endurance/1\n8 {tick}\n"
decoded = subprocess.check_output(["ffmpeg","-v","error","-i",w/"endurance.webm","-f","framemd5","-"],text=True)
assert len({r.split(",")[-1] for r in decoded.splitlines() if r.startswith("0,")}) == len(records)
result = dict(ticks=tick,course_seconds=tick/120,uploads=uploads,terrain_slots=72,
              frames=records,gpu_ms=gpu,warm_median=statistics.median(gpu[1:]))
(w/"endurance.json").write_text(json.dumps(result,indent=2)+"\n")
print(tick,uploads,len(records),result["warm_median"])
