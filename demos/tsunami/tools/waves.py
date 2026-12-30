# waves.py BUOYS.csv OUT.svg HOURS buoy,buoy,... COMPUTED.csv...: records in black, computed levels in colour, around the first wave.
import sys
def table(p):
    L=[l.rstrip('\n').split(',') for l in open(p) if not l.startswith('#')]
    return {h:[(int(r[0]),float(r[i])) for r in L[1:] if r[i]] for i,h in enumerate(L[0])}
b=table(sys.argv[1]); names=sys.argv[4].split(','); hours=float(sys.argv[3]); runs=[table(p) for p in sys.argv[5:]]
W,H=1500,190; out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H*len(names)}" font-family="sans-serif" font-size="13"><rect width="100%" height="100%" fill="white"/>']
for k,n in enumerate(names):
    c=runs[0][n]; top=max(v for _,v in c); start=next(m for m,v in c if v>top/6)-30; stop=start+hours*60
    o=[(m,v) for m,v in b[n] if start<=m<=stop]; big=max([abs(v) for m,v in o]+[abs(v) for m,v in c if start<=m<=stop])
    y0=H*k+H/2; X=lambda m:60+(m-start)/(stop-start)*(W-80); Y=lambda v:y0-v/big*H*.46
    out.append(f'<path d="M60 {y0}H{W-20}" stroke="#ccc"/><text x="4" y="{y0-60}">{n}</text><text x="4" y="{y0-40}">{big:.2f} m</text>')
    for j in range(int(start/30)+1,int(stop/30)+1): out.append(f'<path d="M{X(j*30):.1f} {y0-80}V{y0+80}" stroke="#eee"/><text x="{X(j*30):.0f}" y="{H*k+H-4}" fill="#888">{j*30}</text>')
    for r,col,w in [(o,'black',1.8)]+[([(m,v) for m,v in q[n] if start<=m<=stop],col,1.4) for q,col in zip(runs,('#d11','#15c','#b0b','#e80'))]:
        out.append(f'<polyline fill="none" stroke="{col}" stroke-width="{w}" points="'+' '.join(f'{X(m):.1f},{Y(v):.1f}' for m,v in r)+'"/>')
open(sys.argv[2],'w').write('\n'.join(out)+'</svg>')
