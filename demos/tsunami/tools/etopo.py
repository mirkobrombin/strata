# etopo.py FOLDER OUTPUT: fetches ETOPO 2022 (60 arc-seconds, ice surface) from the ERDDAP server of NOAA in strips of
# 1 degree and keeps one height every 5 arc-minutes: data/etopo5.i16, 4320 by 2160 little-endian i16, metres, from
# longitude 0 to the east and from latitude -90 to the north. A cell with at least half of its 25 points below sea level
# is sea and has the mean of those points; any other cell has the mean of its points at or above sea level.
import array, os, subprocess, sys, time
folder, output = sys.argv[1], sys.argv[2]
base = 'https://oceanwatch.pifsc.noaa.gov/erddap/griddap/ETOPO_2022_v1_60s.nc?z'
W, B = 21600, 5
parts = output + '.parts'; os.makedirs(parts, exist_ok=True)
from multiprocessing.pool import ThreadPool
def fetch(strip):
    name = f'{folder}/strip{strip:03d}.nc'
    if os.path.exists(f'{parts}/{strip:03d}'): return strip, None
    first = strip * 60
    for attempt in range(20):
        code = subprocess.run(['curl', '-sSLg', '-m', '300', '-A', 'curl', f'{base}[({-90 + first / 60 + 1 / 120}):1:({-90 + (first + 59) / 60 + 1 / 120})][(0.0084):1:(359.9916)]', '-o', name], stderr=subprocess.DEVNULL).returncode
        if code == 0 and os.path.getsize(name) > 60 * W * 4: return strip, name
        print('again', strip, code, flush=True); time.sleep(5)
    raise SystemExit('no answer')
for strip, name in ThreadPool(3).imap(fetch, range(180)):
    if name is None: continue
    raw = open(name, 'rb').read()
    # The heights are the last variable of the classic file: 60 rows of 21600 big-endian f32.
    z = array.array('f'); z.frombytes(raw[len(raw) - 60 * W * 4:]); z.byteswap()
    out = array.array('h')
    for row in range(0, 60, B):
        lines = [z[(row + k) * W:(row + k + 1) * W] for k in range(B)]
        for x in range(0, W, B):
            values = [v for line in lines for v in line[x:x + B]]
            wet = [v for v in values if v < 0]
            chosen = wet if len(wet) * 2 >= len(values) else [v for v in values if v >= 0]
            mean = round(sum(chosen) / len(chosen))
            if chosen is wet and mean > -1: mean = -1
            out.append(mean)
    with open(f'{parts}/{strip:03d}', 'wb') as f: out.tofile(f)
    os.remove(name)
    print(strip, min(out), max(out), flush=True)
with open(output, 'wb') as f:
    for strip in range(180): f.write(open(f'{parts}/{strip:03d}', 'rb').read())
for strip in range(180): os.remove(f'{parts}/{strip:03d}')
os.rmdir(parts); print('written', os.path.getsize(output))
