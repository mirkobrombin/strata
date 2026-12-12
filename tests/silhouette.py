import json
import os
import re
import sys
from pathlib import Path

w = Path(os.environ["TMPDIR"])


def components(image):
    parent = []
    sizes = []

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    previous = []
    for row in range(400,1080):
        start = (row*1920+700)*4
        scan = image[start:start+520*4:4]
        current = []
        for run in re.finditer(b"\xff+", scan):
            a, b = run.span()
            node = len(parent)
            parent.append(node)
            sizes.append(b-a)
            for x, y, neighbor in previous:
                if x <= b and a <= y:
                    anchor = root(neighbor)
                    if anchor != node:
                        sizes[node] += sizes[anchor]
                        parent[anchor] = node
            current.append((a,b,node))
        previous = current
    return sorted((size for i,size in enumerate(sizes) if parent[i] == i), reverse=True)


faults = []
detached = {}
steps = []
for i in range(81):
    data = sys.stdin.buffer.read(8294400)
    assert len(data) == 8294400, i
    if i == 78:
        (w/"silhouette.raw").write_bytes(data)
    for x in range(880,1041):
        column = data[(480*1920+x)*4:(855*1920+x)*4:1920*4]
        if b'\x00' in column.strip(b'\x00'):
            faults.append((i,x))
            break
    sizes = components(data)
    assert sizes and sizes[0] > 30000
    if len(sizes) > 1:
        detached[i] = sizes[1:]
    steps.append(max(data[(560*1920+960)*4+1:(855*1920+960)*4+1:1920*4]))
assert not sys.stdin.buffer.read(1)
report = dict(frames=len(steps), roof_holes=faults, detached_area=detached, max_steps=max(steps))
(w/"silhouette.json").write_text(json.dumps(report,indent=2)+"\n")
print(report)
assert not faults and not detached
