#!/usr/bin/env python3
# pictures.py OUTPUT COMMIT FOLDER [EVERY STILL]: makes the files that the page shows first from what `run` wrote as OUTPUT, OUTPUT.record and
# OUTPUT.pictures: still.gz, film.gz and run.json. The film has a picture every EVERY minutes. Its codes are places in the
# list `values`, which has all small levels and every third large one. Needs numpy.
import gzip
import json
import re
import sys

import numpy

output, commit, folder = sys.argv[1:4]
every, still = (int(v) for v in sys.argv[4:6]) if len(sys.argv) > 5 else (8, 240)
record = open(output + '.record').read()


def fact(name):
    found = re.search(rf'^(?:parameter|result) {name.replace(" ", "_")} (\S+)', record, re.M)
    return found.group(1) if found else None


cells = float(fact('cell in arc-minutes'))
close = fact('cell near the rupture in arc-minutes')
minutes = int(float(fact('minutes')))
seal = fact('levels at the buoys').removeprefix('sha256:')
shown, maps = max(20, round(cells)), max(10, round(cells))
size = lambda width: (142 * 60 // width, 190 * 60 // width)
rows, columns = size(shown)
high, wide = size(maps)
raw = numpy.fromfile(output + '.pictures', dtype=numpy.int8)
count = minutes // 4
frames = raw[:count * rows * columns].reshape(count, rows, columns)
rest = raw[count * rows * columns:]
highest, arrival = rest[:high * wide], rest[high * wide:].view(numpy.uint8).reshape(-1, 2)
assert len(arrival) == high * wide
packed = lambda data: gzip.compress(data, 9, mtime=0)
open(folder + '/still.gz', 'wb').write(packed(frames[still // 4 - 1].tobytes() + highest.tobytes() + arrival[:, 0].tobytes() + arrival[:, 1].tobytes()))
land = frames[0] == -128
some = frames[every // 4 - 1::every // 4].astype(numpy.int16)
values = numpy.array([0, 1, 2, 3, 4, *range(6, 127, 3), 127])
nearest = abs(numpy.arange(128)[:, None] - values[None]).argmin(1)
codes = numpy.where(land, 0, numpy.sign(some) * nearest[abs(some).clip(0, 127)])
film = numpy.diff(codes, axis=2, prepend=0).astype(numpy.int8)
open(folder + '/film.gz', 'wb').write(packed(land.astype(numpy.int8).tobytes() + film.tobytes()))
facts = {'cells': round(cells), 'close': round(float(close)) if close else 0, 'floods': 'gets wet and dry' in record, 'hours': minutes // 60, 'every': every, 'values': values.tolist(),
         'still': still, 'shown': shown, 'maps': maps, 'commit': commit, 'print': seal}
json.dump(facts, open(folder + '/run.json', 'w'), separators=(',', ':'))
print(facts, *(len(open(f'{folder}/{name}.gz', 'rb').read()) for name in ('still', 'film')))
