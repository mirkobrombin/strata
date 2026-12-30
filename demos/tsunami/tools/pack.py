# pack.py HEIGHTS NEAR WHOLE FOLDER: the files of heights as the page loads them. HEIGHTS is pacific5.i16, NEAR is japan1.i16 and WHOLE is etopo5.i16, which gives
# the ground of the globe with cells of 15 arc-minutes. Each number becomes its difference from left + below - (below left), then all lower bytes come before all
# upper bytes, then gzip. heights.js undoes it.
import array, gzip, os, sys
heights, near, whole, folder = sys.argv[1:]
os.makedirs(folder, exist_ok=True)
def read(path): a = array.array('h'); a.frombytes(open(path, 'rb').read()); return a
def pack(a, wide, name):
    low, high = bytearray(len(a)), bytearray(len(a))
    for i in range(len(a)):
        left = a[i - 1] if i % wide else 0; below = a[i - wide] if i >= wide else 0; corner = a[i - wide - 1] if i % wide and i >= wide else 0
        d = (a[i] - (left + below - corner)) & 0xffff
        z = ((d << 1) ^ (0xffff if d & 0x8000 else 0)) & 0xffff
        low[i] = z & 255; high[i] = z >> 8
    data = gzip.compress(bytes(low + high), 9, mtime=0)
    open(f'{folder}/{name}.gz', 'wb').write(data); print(name, len(a) * 2, len(data))
pack(read(heights), 2280, 'pacific5.i16'); pack(read(near), 1020, 'japan1.i16')
a = read(whole); out = array.array('h')
for y in range(0, 2160, 3):
    for x in range(0, 4320, 3):
        v = [a[(y + j) * 4320 + x + i] for j in range(3) for i in range(3)]; wet = [h for h in v if h < 0]
        v = wet if len(wet) >= 5 else [h for h in v if h >= 0]
        out.append(round(sum(v) / len(v)))
pack(out, 1440, 'earth15.i16')
