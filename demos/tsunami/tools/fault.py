# fault.py BASIC_INVERSION.PARAM COMPLETE_INVERSION.FSP OUTPUT.CSV: the finite fault of the USGS as one line for each
# rectangle, in SI units but for the angles in degrees. The fsp file gives the middle of each rectangle. The param file gives
# another corner of it, and the times and the slip, which the two files have in common.
import sys
middle=[[float(x) for x in l.split()] for l in open(sys.argv[2]) if l.strip() and not l.startswith('%')]
out=[]; size=None
for l in open(sys.argv[1]):
    if l.startswith('#Fault_segment'):
        w=l.replace('=',' ').split(); size=(w[w.index('Dx')+1],w[w.index('Dy')+1]); size=tuple(float(s.replace('km',''))*1000 for s in size)
    if l.startswith('#'): continue
    p=[float(x) for x in l.split()]
    if len(p)!=11: continue
    lat,lon,dep,slip,rake,strike,dip,start,rise,fall,_=p
    m=middle[len(out)]; assert abs(m[5]-slip/100)<1e-4 and abs(m[6]-rake)<1e-3 and m[7]==start
    out.append((m[0],m[1],m[4]*1000,slip/100,rake,strike,dip,start,rise,fall,*size))
with open(sys.argv[3],'w') as f:
    f.write('# Finite fault of the earthquake of 11 March 2011, 05:46:24 UTC. U.S. Geological Survey, National Earthquake\n# Information Center, product usp000hvnu, version of 17 October 2018, files\n# complete_inversion.fsp and basic_inversion.param. Public domain.\n# https://earthquake.usgs.gov/earthquakes/eventpage/official20110311054624120_30/finite-fault\n')
    f.write('latitude,longitude,depth_m,slip_m,rake_deg,strike_deg,dip_deg,start_s,rise_s,fall_s,length_m,width_m\n')
    for r in out: f.write(','.join('%.6g'%x if i>1 else '%.4f'%x for i,x in enumerate(r))+'\n')
print(len(out),size)
