import os
import subprocess
import tempfile
import time
from pathlib import Path

w = Path(os.environ["TMPDIR"])
binary = Path(os.environ.get("STRATA_TEST_HOST", w / "headless"))
processes = []


def launch(name, mode, target):
    with (w / (name + ".log")).open("wb") as out:
        p = subprocess.Popen([binary, mode, target], stdout=out)
    processes.append(p)
    return p


def snapshots(name):
    lines = (w / (name + ".log")).read_text().splitlines()
    return [s for s in lines if s.startswith("pulse/1 ")]


with tempfile.TemporaryDirectory(dir=w) as room:
    try:
        host = launch("host", "--host", room)
        blue = Path(room) / "blue.seat"
        orange = Path(room) / "orange.seat"
        for _ in range(100):
            if orange.exists() or host.poll() is not None:
                break
            time.sleep(.02)
        assert host.poll() is None
        assert all(p.stat().st_mode & 0o777 == 0o600 for p in (blue, orange))
        first = launch("blue", "--peer", blue)
        time.sleep(.2)
        second = launch("orange", "--leave", orange)
        assert second.wait(timeout=10) == 0
        time.sleep(.85)
        resumed = launch("resume", "--peer", orange)
        assert first.wait(timeout=15) == resumed.wait(timeout=4) == host.wait(timeout=4) == 0
        events = (w / "host.log").read_text().splitlines()
        assert events[:3] == ["playing", "waiting", "playing"], events
        assert snapshots("blue")[-1] == snapshots("resume")[-1] == snapshots("host")[-1]
        assert int(snapshots("resume")[0].split()[1]) > int(snapshots("orange")[-1].split()[1])
        assert snapshots("host")[-1].split()[4] == "3"
        print(events[:3], snapshots("host")[-1])
    finally:
        for p in processes:
            if p.poll() is None:
                p.terminate()
                p.wait(timeout=3)
