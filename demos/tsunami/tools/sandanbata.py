# sandanbata.py FOLDER OUTPUT: the phase speeds that the results of 30 December 2026 use. Table for an ocean 4 km deep of
# O. Sandanbata, S. Watada, T.-C. Ho and K. Satake, Geophysical Journal International 226, 1975 to 1985, 2021, from the page of the authors. The table has no
# written license, so it is not in this repository. FOLDER is new and empty.
import hashlib, subprocess, sys
folder, output = sys.argv[1:]
address = 'https://www.eri.u-tokyo.ac.jp/people/watada/tsunami/PREM_tsunami_dispersion/Watada_etal_2014_Fig7/mode.dat_4.0km_strf_sp.dat'
name = folder + '/table.dat'
subprocess.run(['curl', '-sSLf', '-m', '60', address, '-o', name], check=True)
raw = open(name, 'rb').read(); found = hashlib.sha256(raw).hexdigest()
if found != 'd8f40efbd10698c697f9aa93e249d5f3b75e7bf5e54ce7a8605f60c4ef4395fb': sys.exit(f'the table has changed: {found}')
rows = [line.split() for line in raw.decode('latin-1').splitlines() if line.strip() and not line.startswith('#')]
with open(output, 'w') as file:
    file.write('angular_frequency,speed_m_s\n')
    for row in rows: file.write(f'{row[1]},{row[3]}\n')
print(len(rows))
