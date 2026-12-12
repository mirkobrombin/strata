import hashlib
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

cook = Path(os.environ["TMPDIR"]) / "cook"


def run(*args, fail=False):
    result = subprocess.run([cook, *args], stdout=subprocess.PIPE, timeout=10)
    if fail:
        assert 0 < result.returncode <= 5 and not result.stdout
    else:
        result.check_returncode()
    return result.stdout


with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as work:
    cache = Path(work) / "assets"
    source = Path(work) / "source.obj"
    source.write_bytes(run("--smooth"))
    expected = run(source)
    run("--import", source, "car", cache)
    blob = cache / (hashlib.sha256(expected).hexdigest() + ".bvh")
    key = cache / ("obj2-" + hashlib.sha256(source.read_bytes()).hexdigest() + ".key")
    ref = cache / "car.asset"
    assert blob.read_bytes() == run("--read", "car", cache) == expected
    stamps = [p.stat().st_ino for p in (blob, key, ref)]
    run("--import", source, "car", cache)
    assert stamps == [p.stat().st_ino for p in (blob, key, ref)]
    source = source.rename(Path(work) / "moved.obj")
    run("--import", source, "car", cache)
    assert ref.read_text().splitlines()[-1] == str(source)
    assert blob.stat().st_ino == stamps[0]
    for name in ("", "a/b", "..", "../escape", "a" * 81):
        run("--import", source, name, cache, fail=True)
        run("--read", name, cache, fail=True)
    for p in (ref, blob):
        p.write_bytes(p.read_bytes()[:-1])
        run("--read", "car", cache, fail=True)
        run("--import", source, "car", cache)
        assert run("--read", "car", cache) == expected
    source.write_text("invalid")
    run("--import", source, "car", cache, fail=True)
    assert run("--read", "car", cache) == expected
    source.write_bytes(run("--knot"))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda i: run("--import", source, str(i), cache), range(8)))
    run("--import", source, "car", cache)
    updated = run(source)
    assert updated != expected
    for name in ["car"] + list(map(str, range(8))):
        assert run("--read", name, cache) == updated
    assert len(list(cache.glob("*.bvh"))) == 2
    assert len(list(cache.glob("*.key"))) == 2
    ref.write_bytes((cache / "0.asset").read_bytes())
    run("--read", "car", cache, fail=True)
    print("Cache hit, move, invalid edit, corruption, ID isolation and concurrent cooking passed")
