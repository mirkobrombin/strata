# near.py FOLDER OUTPUT WEST EAST SOUTH NORTH: heights of ETOPO 2022 (60 arc-seconds, ice surface) for a box in whole degrees, from the ERDDAP
# server of NOAA: little-endian i16, metres, from the south-west corner to the east and then to the north. FOLDER is new and empty.
import array, os, subprocess, sys
folder, output = sys.argv[1], sys.argv[2]
west, east, south, north = map(int, sys.argv[3:])
base = 'https://oceanwatch.pifsc.noaa.gov/erddap/griddap/ETOPO_2022_v1_60s.nc?z'
wide, high = (east - west) * 60, (north - south) * 60
name = folder + '/near.nc'
half = 1 / 120
subprocess.run(['curl', '-sSLgf', '-m', '600', '-A', 'curl', f'{base}[({south + half}):1:({north - half})][({west + half}):1:({east - half})]', '-o', name], check=True)
raw = open(name, 'rb').read()
# The heights are the last variable of the classic file: big-endian f32.
z = array.array('f'); z.frombytes(raw[len(raw) - wide * high * 4:]); z.byteswap()
out = array.array('h', (round(v) if abs(v) >= 1 else (-1 if v < 0 else 0) for v in z))
with open(output, 'wb') as f: out.tofile(f)
print(wide, high, min(out), max(out), os.path.getsize(output))
