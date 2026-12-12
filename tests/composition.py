import hashlib
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

w = Path(os.environ["TMPDIR"])
assets = Path(os.environ["STRATA_ASSETS"])
source = Path("templates/still-life/still.scene")
saved = w/"saved.scene"
edited = w/"edited.scene"
invalid = w/"invalid.scene"
size = 1920*1080*4
expected = size + (8 + 7*24)*4
for key in ["loop", "plinth", "glaze"]:
    digest = (assets/(key+".asset")).read_text()[64:128]
    expected += (assets/(digest+".bvh")).stat().st_size
report = {}


def edit(*args, fail=False):
    run = subprocess.run([w/"headless", *args], capture_output=True, timeout=10)
    assert run.returncode == (3 if fail else 0), (args, run.stderr)


def gpu(path, label, pick=False, fail=False):
    cmd = "--scene-ids" if pick else "--scene"
    result = subprocess.run([w/"devices", cmd], env=dict(os.environ, STRATA_SCENE=str(path)),
                            capture_output=True, timeout=90)
    log = result.stderr.decode()
    assert "VUID-" not in log and "Validation Error" not in log and "ERROR:" not in log, log[-900:]
    if fail:
        assert result.returncode == 1 and not result.stdout and "DispatchTime " not in log
        return
    assert result.returncode == 0 and len(result.stdout) == size, log[-900:]
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    t = next(line.split() for line in log.splitlines() if line.startswith("DispatchTime "))
    assert int(t[8]) == expected, (label, t[8], expected)
    report[label] = dict(storage=expected, gpu_ms=int(t[7])/1e6, sha256=hashlib.sha256(result.stdout).hexdigest())
    if pick:
        ids = memoryview(result.stdout).cast("I")
        counts = Counter(ids)
        assert set(counts) == {0, 2, 4, 5, 6}, counts
        report[label]["ids"] = dict(counts)
        return ids
    if label in ("original", "edited", "finish"):
        subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-s","1920x1080","-pix_fmt","rgba",
                        "-i","-","-frames:v","1",w/(label+".png")], input=result.stdout, check=True)
    return result.stdout


edit("--save-scene", source, saved)
canonical = saved.read_bytes()
edit("--save-scene", saved, saved)
assert canonical == saved.read_bytes()
text = source.read_text()
for bad in [text[:-1], text.replace("scene/1", "scene/2"), text.replace("2 1 glaze", "1 1 glaze"),
            text.replace("3 1 -", "3 5 -"), text.replace("glaze", "../glaze"),
            text.replace("glaze", "Glaze"), text.replace("2.12 0", "0 0"),
            text.replace("0.89 0 0", "0 0 0", 1), text.replace("0.96 0.18", "2 0.18"),
            text+"7 0 - 1 0 0 0 1 0 0 0 1 0 0 0 inherit\n"*33]:
    invalid.write_text(bad)
    edit("--save-scene", invalid, saved, fail=True)
    assert saved.read_bytes() == canonical
edit("--move-node", saved, saved, "404", "1", "2", "3", fail=True)
edit("--finish-node", saved, saved, "1", "inherit", fail=True)
assert saved.read_bytes() == canonical
invalid.write_text(text.replace("glaze", "absent"))
gpu(invalid, "missing", fail=True)
record = assets/"loop.asset"
raw = record.read_bytes()
blob = assets/(raw[64:128].decode()+".bvh")
content = blob.read_bytes()
try:
    record.write_bytes(raw[:-1])
    gpu(saved, "record", fail=True)
    record.write_bytes(raw)
    blob.write_bytes(content[:-1]+bytes([content[-1]^1]))
    gpu(saved, "blob", fail=True)
finally:
    record.write_bytes(raw)
    blob.write_bytes(content)

ids = gpu(source, "source_ids", True)
original = gpu(source, "original")
assert original == gpu(saved, "restored")
alias = w/"alias.scene"
alias.write_text(text.replace("6 0 loop", "6 0 twin"))
assert ids == gpu(alias, "alias", True)
edit("--move-node", saved, edited, "3", "2.6", "0", "1.54")
moved = gpu(edited, "moved_ids", True)
for key in [4, 5]:
    assert sum(a == key and b != key for a,b in zip(ids,moved)) > 2000
assert all((a == 6) == (b == 6) for a,b in zip(ids,moved))
assert gpu(edited, "edited") != original
edit("--finish-node", saved, edited, "5", "0.12 0.24 0.8 0.85 0.23")
assert ids == gpu(edited, "finish_ids", True)
paint = gpu(edited, "finish")
difference = sum(abs(paint[i*4+2]-original[i*4+2]) > 8 for i, key in enumerate(ids) if key == 5)
assert difference > 5000
report["repainted"] = difference
camera = w/"camera.scene"
camera.write_text(text.replace("camera 1.15", "camera -2.1"))
assert gpu(camera, "camera", True) != ids
(w/"scene.json").write_text(json.dumps(report,indent=2)+"\n")
print(report["source_ids"], "changed blue samples", difference)
