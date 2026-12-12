import itertools
import json
import os
from pathlib import Path

w = Path(os.environ["TMPDIR"])
raw = (w/"section.raw").read_bytes()
assert len(raw) == 960*480*4
sections = {}
for row, name in enumerate(["caliper","handle","lens","bore","wall","spoke","tail"]):
    values = raw[row*3840:(row+1)*3840:4]
    origin = 500 if row in (0,1,5) else 1550
    runs = []
    for material, group in itertools.groupby(values):
        length = len(list(group))
        runs.append((material,origin,origin+length))
        origin += length
    sections[name] = runs
print(sections)
(w/"sections.json").write_text(json.dumps(sections,indent=2)+"\n")


def span(name, material):
    matches = [(a,b) for m,a,b in sections[name] if m == material]
    return max(matches, key=lambda pair: pair[1]-pair[0])


assert span("caliper",6)[1] < 900
assert span("caliper",6)[1]-span("caliper",6)[0] > 80
assert span("handle",8)[0]-span("handle",0)[1] >= 15
assert span("lens",11)[1]-span("lens",11)[0] >= 30
assert span("wall",18)[1]-span("wall",18)[0] > 140
assert all(m != 18 for m,a,b in sections["bore"])
assert span("spoke",3)[0]-span("spoke",5)[1] > 35
assert span("tail",16)[0]-span("tail",15)[1] >= 3
