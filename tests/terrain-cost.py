import hashlib
import json
import os
import statistics
import subprocess
import sys
from pathlib import Path

os.environ.update(VK_INSTANCE_LAYERS="VK_LAYER_KHRONOS_validation",
                  VK_LOADER_DEBUG="layer,error", STRATA_PROFILE="1")
w = Path(os.environ["TMPDIR"])
paths = dict(zip(("baseline", "overlap"), sys.argv[1:], strict=True))
summary = {name: dict(medians_ms=[], p95_ms=[]) for name in paths}
for label in ("baseline", "overlap", "overlap", "baseline", "baseline", "overlap"):
    log = w / "pair.log"
    digest = hashlib.sha256()
    with log.open("wb") as error, subprocess.Popen([paths[label], "--trial"], stdout=subprocess.PIPE,
                                                    stderr=error) as game:
        for i in range(80):
            frame = game.stdout.read(960*540*4)
            assert len(frame) == 960*540*4
            digest.update(frame)
        assert not game.stdout.read(1) and game.wait() == 0
    data = log.read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in data
    assert all(term not in data for term in ("VUID-", "Validation Error", "ERROR:"))
    times = [int(s.split()[-2]) / 1e6 for s in data.splitlines() if s.startswith("DispatchTime ")]
    assert len(times) == 80
    item = summary[label]
    assert item.setdefault("sha256", digest.hexdigest()) == digest.hexdigest()
    item["medians_ms"].append(statistics.median(times[1:]))
    item["p95_ms"].append(sorted(times[1:])[75])
print(json.dumps(summary, indent=2))
