import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

w = Path(os.environ["TMPDIR"])
source = Path("templates/still-life/still.scene")
clip = source.with_name("orbit.motion")
app = w/"headless"


def call(*args, fail=False, **variables):
    result = subprocess.run(args, env={**os.environ, **variables}, capture_output=True)
    assert (result.returncode > 0 if fail else result.returncode == 0), (args, result.stderr[-500:])
    assert b"Validation Error" not in result.stderr
    return result.stdout


with tempfile.TemporaryDirectory(dir=w) as folder:
    root = Path(folder)
    sampled = root/"sample.scene"
    bad = root/"bad.motion"
    call(app, "--save-scene", source, sampled)
    initial = sampled.read_bytes()
    hashes = {}
    for frame in [*range(72), 36, 1, 0, 71]:
        call(app, "--sample-scene", source, clip, str(frame), sampled)
        pose = sampled.read_bytes()
        if not frame:
            assert pose == initial
        digest = hashlib.sha256(pose).digest()
        assert hashes.setdefault(frame, digest) == digest
    assert len(set(hashes.values())) == 72
    for line in ["44 x 0 0 hold", "0 focal 0 21 ease", "1 yaw 2 0 ease", "2 y 0 1 curve",
                 "2 x 0 0 ease\n2 x 0 1 ease", "0 eye-x 0 0 hold\n0 eye-z 0 0 hold"]:
        bad.write_text("strata.motion/1 2\n"+line+"\n")
        call(app, "--sample-scene", source, bad, "0", sampled, fail=True)
        assert sampled.read_bytes() == pose
    for frame in ("-1", "72"):
        call(app, "--sample-scene", source, clip, frame, sampled, fail=True)
        assert sampled.read_bytes() == pose
    print("72 unique poses, 4 seeks, 8 rejected edits")
    if "--gpu" in sys.argv:
        os.environ.update(STRATA_ASSETS=str(w/"still-assets"), STRATA_SCENE=str(source),
                          STRATA_MOTION=str(clip), VK_LOADER_DEBUG="layer,error")
        device = w/"devices"
        for frame in (71, 0, 36, 1):
            call(app, "--sample-scene", source, clip, str(frame), sampled)
            expected = call(device, "--scene-ids", STRATA_SCENE=str(sampled))
            actual = call(device, "--motion-ids", STRATA_FRAME=str(frame))
            assert len(actual) == 8294400 and actual == expected
        bad.write_text(clip.read_text().replace("1 72", "1 3").replace(" 71 ", " 2 "))
        seq = call(device, "--motion-ids", STRATA_MOTION=str(bad))
        assert len(seq) == 3*8294400
        for i in range(3):
            assert seq[i*8294400:(i+1)*8294400] == call(device, "--motion-ids", STRATA_MOTION=str(bad), STRATA_FRAME=str(i))
        print("GPU scene IDs match saved poses and sequential playback")
