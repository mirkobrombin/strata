import os
import subprocess
import tempfile
from pathlib import Path

w = Path(os.environ["TMPDIR"])
game = Path("templates/relay")
level = (game / "level.txt").read_text()
route = (game / "route.txt").read_text()


def run(keys, result, room=level):
    with tempfile.TemporaryDirectory(dir=w) as temp:
        path = Path(temp)
        (path / "level").write_text(room)
        (path / "keys").write_text(keys)
        test = subprocess.run([w / "headless", "--level", path / "level", path / "keys"],
                              timeout=5, capture_output=True, text=True)
        assert test.returncode == result, (test.returncode, result, test.stderr)
        return [list(map(int, line.split())) for line in test.stdout.splitlines()]


trace = run(route, 0)
assert len(trace) == len(route)-1 and trace[-1][3:] == [31, 0]
assert trace == run(route, 0)
fall = run("d"*55+"."*40+"\n", 1)
assert fall[42] == [43, 600, 4600, 16, 1]
assert fall[-1][1] == 1416 and fall[-1][-1] == 1
recovery = run(route[:69]+"d"*25+"."*55+"\n", 1)
assert recovery[-1][1] == 4600 and recovery[-1][-1] == 1
held = run("j"*90+"\n", 1)
assert held[20][2] < 3600 and held[-1][2] > 4600
for invalid in (level[:-1], level.replace("S","."), level.replace("#","?"),
                level.replace("E","."), level.replace(".", "*", 10)):
    run(route, 2, invalid)
run("x\n", 2)
run(route[:-1], 2)
print("All pickups, exit, reset, checkpoint, held jump and malformed rooms passed")
