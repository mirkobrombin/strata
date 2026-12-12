import csv
import hashlib
import json
import os
import subprocess
from pathlib import Path

w = Path(os.environ["TMPDIR"])
source = memoryview((w/"enamel.cl").read_bytes())[8:].cast("i")
root = source[0]+1
table = root+source[root+6]
images = table+1+source[table]*2
width, height = source[images:images+2]
assert (width, height) == (1024, 512)
pages = 0
while min(width, height) >= 64 and width*height > 4096:
    pages += width*height//4096
    width, height = width//2, height//2


def compare(name, budget):
    log = (w/(name+".log")).read_text()
    assert 'Insert instance layer "VK_LAYER_KHRONOS_validation"' in log
    assert not any(word in log for word in ("VUID-", "Validation Error", "ERROR:"))
    control = json.loads((w/"stream.json").read_text())["frames"]
    timings = [s.split() for s in log.splitlines() if s.startswith("DispatchTime ")]
    feedback = list(csv.DictReader((w/(name+".csv")).read_text().splitlines()))
    assert len(timings) == len(control) == 9 and len(feedback) == 8
    size = 1920*1080*4
    rows = []
    resident = 0
    with (w/(name+".raw")).open("rb") as tiles, (w/"stream-geometry.raw").open("rb") as full:
        for frame, timing in enumerate(timings):
            target, actual = full.read(size), tiles.read(size)
            assert len(target) == len(actual) == size and int(timing[2]) == frame
            assert hashlib.sha256(target).hexdigest() == control[frame]["sha256"]
            assert actual[3::4] == target[3::4]
            storage = int(timing[-1])
            assert storage == control[frame]["storage_bytes"] - (pages-budget)*4096*4 + pages*7*4
            histogram = [0]*256
            for a,b in zip(target, actual):
                histogram[abs(a-b)] += 1
            histogram[0] -= 1920*1080
            samples = sum(histogram)
            delta = sum(index*n for index,n in enumerate(histogram))/samples
            cumulative = 0
            for p99, count in enumerate(histogram):
                cumulative += count
                if cumulative*100 >= samples*99:
                    break
            row = dict(frame=frame, mae=delta, p99=p99, channels_over_8=sum(histogram[9:]),
                       gpu_ms=int(timing[7])/1e6, storage_bytes=storage,
                       full_bytes=control[frame]["storage_bytes"], sha256=hashlib.sha256(actual).hexdigest())
            if frame < 8:
                stats = {k:int(v) for k,v in feedback[frame].items()}
                assert set(stats) == {"requests", "misses", "uploads", "evictions"}
                assert 0 < stats["requests"] and 0 <= stats["misses"] <= stats["requests"]
                assert 0 <= stats["uploads"] <= budget//2 and 0 <= stats["evictions"] <= resident
                resident += stats["uploads"] - stats["evictions"]
                assert 0 <= resident <= budget
                row.update(next_update=stats, next_resident=resident)
            if (frame in (0, 2, 3, 5) and budget == 64) or (frame == 5 and budget == 16):
                subprocess.run(["ffmpeg","-v","error","-y","-s","1920x1080","-pix_fmt","rgba",
                                "-f","rawvideo","-i","-","-frames:v","1",w/f"{name}{frame}.png"],
                               input=actual, check=True)
            print(frame, round(delta, 5), row.get("next_update"), flush=True)
            rows.append(row)
        assert not full.read(1) and not tiles.read(1)
    assert rows[0]["mae"] > rows[2]["mae"] and rows[3]["mae"] > rows[5]["mae"]
    assert rows[2]["sha256"] == rows[8]["sha256"]
    assert rows[3]["next_update"]["evictions"] > 0
    (w/(name+".json")).write_text(json.dumps(rows, indent=2)+"\n")
    return rows


normal = compare("tiles", 64)
small = compare("small", 16)
assert normal[2]["mae"] < .02 and normal[5]["mae"] < .05
assert small[2]["mae"] < .1 and small[5]["mae"] < .6
assert normal[0]["sha256"] == small[0]["sha256"]
assert normal[2]["mae"] < small[2]["mae"]
assert normal[5]["mae"] < small[5]["mae"]
for option in ("STRATA_TILE_PAGES", "STRATA_TILE_UPLOADS"):
    for bad in ("0", "65", "x"):
        result = subprocess.run([w/"devices","--stream-textures"], input=(w/"enamel.cl").read_bytes(),
                                env=dict(os.environ, **{option:bad}), capture_output=True, timeout=10)
        assert result.returncode == 1 and not result.stdout and b"DispatchTime " not in result.stderr
