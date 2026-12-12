import hashlib
import os
import subprocess
import sys
from pathlib import Path

w = Path(os.environ["TMPDIR"])
raw = (w/"poses.bin").read_bytes()
terrain = raw[:2101250]
poses = [raw[i:i+18] for i in range(len(terrain),len(raw),18)]
assert len(poses) == 144 and len(poses[-1]) == 18
size = 1920*1080*4


def render(indices):
    result = subprocess.run([sys.argv[1], "--resolve"],
                            input=terrain+b"".join(poses[i] for i in indices),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert result.returncode == 1 and len(result.stdout) == size*len(indices)
    assert b"VUID-" not in result.stderr and b"Validation Error" not in result.stderr
    assert b'Insert instance layer "VK_LAYER_KHRONOS_validation"' in result.stderr
    return [result.stdout[j:j+size] for j in range(0,len(result.stdout),size)]


cold, = render([143])
warm = render([0,1,143])
assert warm[1] != cold and warm[-1] == cold
print("Cold and cut SHA256", hashlib.sha256(cold).hexdigest())
still = render([143]*9)
assert len(set(map(hash, still))) > 5 and still[0] == cold
print("Jittered frames", len(set(map(hash, still))))
