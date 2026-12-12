import hashlib
import json
import os
import statistics
from pathlib import Path

w = Path(os.environ["TMPDIR"])
log = (w/"art.log").read_text()
assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
assert not any(term in log for term in ("VUID-", "Validation Error", "ERROR:"))
gpu = [int(s.split()[7])/1e6 for s in log.splitlines() if s.startswith("DispatchTime ")]
hashes = []
for i in range(1,6):
    image = (w/f"road{i}.png").read_bytes()
    assert image[16:24] == bytes.fromhex("0000078000000438")
    hashes.append(hashlib.sha256(image).hexdigest())
assert len(gpu) == 81 and len(set(hashes)) == 5
report = dict(indices=[7,25,36,53,78], png_sha256=hashes, gpu_ms_median=statistics.median(gpu),
              gpu_ms_p95=sorted(gpu)[76], dispatch_ms=gpu)
(w/"road.json").write_text(json.dumps(report,indent=2)+"\n")
