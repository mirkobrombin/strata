# phase.py LIBRARY LEVELS.csv DATA SPEEDS.csv OUTPUT.csv: applies the phase correction to the levels that `run` wrote, with any table of phase speeds. LEVELS.csv.record
# gives the cells and the step. LIBRARY is the shared library of python/tsunami.py, DATA has fault.csv and stations.csv.
import ctypes, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'python'))
import tsunami
library, source, data, speeds, output = sys.argv[1:]
c = tsunami.Library(library).c
record = open(source + '.record').read(); fact = lambda name: float(re.search(rf'^parameter {name} (\S+)', record, re.M).group(1))
names, rows = tsunami.table(source); columns = [list(column) for column in zip(*rows)]
fault, words = pathlib.Path(data, 'fault.csv').read_bytes(), pathlib.Path(speeds).read_bytes()
for buoy, latitude, longitude in tsunami.table(pathlib.Path(data, 'stations.csv'))[1]:
    at = names.index('%.0f' % buoy); levels = (ctypes.c_double * len(rows))(*columns[at])
    if not c.tsunami_correct(levels, len(rows), latitude, longitude, fault, words, int(fact('cell_in_arc-minutes')), fact('step_in_seconds')): sys.exit('a table cannot be read')
    columns[at] = list(levels)
with open(output, 'w') as file:
    file.write(','.join(names) + '\n')
    for row in zip(*columns): file.write(','.join('' if x != x else repr(x).removesuffix('.0') for x in row) + '\n')
