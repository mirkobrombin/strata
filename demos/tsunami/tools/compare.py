# compare.py COMPUTED.csv RECORDS.csv NOISE.csv [OUTPUT.csv]: how the computed level at each buoy differs from the record.
# The steps are the same for every buoy:
# first crest: the first level that is the highest for the 12 minutes after it and at least half of the highest one in the 90
#   minutes from the start of the search. The search starts when the computed level first passes 1 cm, and in the record 20
#   minutes before the computed arrival;
# arrival: the last minute before that crest when the level was below a quarter of it, plus one;
# error: root mean square of the difference from 30 minutes before the computed arrival to 60 minutes after it (first wave) and
#   to 180 minutes after it, over the root mean square of the record in the same minutes: 1 is what a flat sea would get;
# delay: the shift of the computed level, up to 40 minutes, that makes the error of the first wave smallest.
import sys,math
def table(p):
    L=[l.rstrip('\n').split(',') for l in open(p) if not l.startswith('#')]
    return L[0],[[float(x) if x else None for x in r] for r in L[1:]]
hc,c=table(sys.argv[1]); hb,b=table(sys.argv[2]); hs,s=table(sys.argv[3])
C={h:{int(r[0]):r[i] for r in c} for i,h in enumerate(hc)}; B={h:{int(r[0]):r[i] for r in b} for i,h in enumerate(hb)}
last=int(c[-1][0])
def crest(rec,start):
    seq=[(m,rec[m]) for m in range(start,min(last,start+90)) if rec.get(m) is not None]
    if len(seq)<45: return None
    top=max(v for _,v in seq)
    if top<=0: return None
    m,v=next((m,v) for k,(m,v) in enumerate(seq) if v>=top/2 and all(v>=w for n,w in seq[k:] if n<=m+12))
    low=[n for n,w in seq if n<m and w<v/4]
    return (max(low)+1 if low else seq[0][0]),m,v
out=[]; left=[]
for r in s:
    n='%d'%r[0]; m=C[n]; o=B[n]; noise=r[1]
    start=next((k for k in sorted(m) if m[k]>0.01),None)
    if start is None: left.append((n,'the computed wave stays below 1 cm')); continue
    fm=crest(m,start); fo=crest(o,max(5,fm[0]-20))
    if not fo: left.append((n,'no level above zero, or less than 45 minutes of record, in the minutes of the first wave')); continue
    if fo[2]<4*noise: left.append((n,'the first wave is less than four times the noise of the record'));
    def err(d,after):
        v=[((o[k]-m.get(k-d,0.0))**2,o[k]**2) for k in range(max(0,fm[0]-30),min(last,fm[0]+after)) if o.get(k) is not None and k-d<=last]
        return math.sqrt(sum(x for x,_ in v)/sum(y for _,y in v)),math.sqrt(sum(x for x,_ in v)/len(v))
    d=min(range(-40,41),key=lambda d:err(d,60)[0])
    out.append((n,0,0,fo,fm,err(0,60),err(0,180),d,err(d,60)))
out.sort(key=lambda x:x[4][0])
print('buoy  | arrival min: record comp diff | first crest m: record comp ratio | error first wave: m, relative | 3 h | delay, relative after')
for n,la,lo,fo,fm,e,l,d,ed in out:
    print(f"{n} | {fo[0]:5d} {fm[0]:5d} {fm[0]-fo[0]:+4d} | {fo[2]:.3f} {fm[2]:.3f} {fm[2]/fo[2]:.2f} | {e[1]:.3f} {e[0]:.2f} | {l[0]:.2f} | {d:+3d} {ed[0]:.2f}")
for x in left: print(*x)
med=lambda v:sorted(v)[len(v)//2]
print(f"median of {len(out)}: ratio {med([x[4][2]/x[3][2] for x in out]):.2f}, arrival {med([x[4][0]-x[3][0] for x in out]):+d} min, error {med([x[5][0] for x in out]):.2f}, 3 h {med([x[6][0] for x in out]):.2f}, delay {med([x[7] for x in out]):+d} min, error after it {med([x[8][0] for x in out]):.2f}")
if len(sys.argv)>4:
    with open(sys.argv[4],'w') as f:
        f.write('buoy,arrival_record_min,arrival_computed_min,crest_record_m,crest_computed_m,error_first_wave_m,error_first_wave_relative,error_3h_relative,delay_min,error_after_delay_relative\n')
        for n,la,lo,fo,fm,e,l,d,ed in out: f.write(f"{n},{fo[0]},{fm[0]},{fo[2]:.4f},{fm[2]:.4f},{e[1]:.4f},{e[0]:.3f},{l[0]:.3f},{d},{ed[0]:.3f}\n")
