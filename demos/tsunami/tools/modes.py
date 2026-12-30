# modes.py [WATER] > TABLE.csv: phase speed of a tsunami in an ocean 4 km deep on an elastic Earth with gravity, for periods from a day to half a minute.
# modes.py WATER TABLE: the same at the orders of a table of Watada and others, with the difference in frequency for each.
# Equations: Alterman, Jarosch and Pekeris, 1959, spheroidal oscillations of order n. Earth: PREM, Dziewonski and Anderson, 1981, with 1 km more of water in
# the place of rock. WATER is `sea` (UNESCO equation of state of 1980, salinity 35, 0 degrees Celsius), `constant` (1020 kg/m3 everywhere) or `weight`
# (1020 kg/m3 at the surface, compressed by its weight). Needs numpy and scipy.
import functools
import sys

import numpy as np
from scipy.linalg import expm

G = 6.670e-11  # the value of the time of PREM. It gives the gravity that the authors publish
a = 6371e3
DEPTH = 4e3
WATER = sys.argv[1] if len(sys.argv) > 1 else 'sea'
# Top of the layer in km, then density, vertical and horizontal speed of P, those of S, and eta, as polynomials of radius over a.
P = [
 (1221.5, (13.0885,0,-8.8381), (11.2622,0,-6.3640), None, (3.6678,0,-4.4475), None, (1,)),
 (3480.0, (12.5815,-1.2638,-3.6426,-5.5281), (11.0487,-4.0362,4.8023,-13.5732), None, (0,), None, (1,)),
 (3630.0, (7.9565,-6.4761,5.5283,-3.0807), (15.3891,-5.3181,5.5242,-2.5514), None, (6.9254,1.4672,-2.0834,0.9783), None, (1,)),
 (5600.0, (7.9565,-6.4761,5.5283,-3.0807), (24.9520,-40.4673,51.4832,-26.6419), None, (11.1671,-13.7818,17.4575,-9.2777), None, (1,)),
 (5701.0, (7.9565,-6.4761,5.5283,-3.0807), (29.2766,-23.6027,5.5242,-2.5514), None, (22.3459,-17.2473,-2.0834,0.9783), None, (1,)),
 (5771.0, (5.3197,-1.4836), (19.0957,-9.8672), None, (9.9839,-4.9324), None, (1,)),
 (5971.0, (11.2494,-8.0298), (39.7027,-32.6166), None, (22.3512,-18.5856), None, (1,)),
 (6151.0, (7.1089,-3.8045), (20.3926,-12.2569), None, (8.9496,-4.4597), None, (1,)),
 (6291.0, (2.6910,0.6924), (0.8317,7.2180), (3.5908,4.6172), (5.8582,-1.4678), (-1.0839,5.7176), (3.3687,-2.4778)),
 (6346.6, (2.6910,0.6924), (0.8317,7.2180), (3.5908,4.6172), (5.8582,-1.4678), (-1.0839,5.7176), (3.3687,-2.4778)),
 (6356.0, (2.900,), (6.800,), None, (3.900,), None, (1,)),
 (6371 - DEPTH / 1e3, (2.600,), (5.800,), None, (3.200,), None, (1,)),
 (6371.0, (1.020,), (1.450,), None, (0,), None, (1,)),
]
Q = (84.6, 0, 312, 312, 312, 143, 143, 143, 80, 600, 600, 600, 0)  # of the shear modulus, for a period of 1 s
val = lambda c, x: sum(k * x ** i for i, k in enumerate(c))
tops = [p[0] * 1e3 for p in P]; lows = [0.0] + tops[:-1]
def sea(r):
    # UNESCO equation of state of 1980 for salinity 35 and 0 degrees Celsius: density, and the speed of sound that gives this density by weight alone.
    if r not in seas:
        p = 0.0
        for _ in range(6): p = 1028.106 * 9.818 * (a - r) / 1e5 * (1 + p / (2 * 21582.27))
        k = lambda p: 21582.27 + p * (3.359406 + 5.03217e-5 * p)
        d = lambda p: 1028.106 / (1 - p / k(p))
        seas[r] = d(p), np.sqrt(2e5 / (d(p + 1) - d(p - 1)))
    return seas[r]
seas = {}
@functools.cache
def rho(i, r):
    if i == len(P) - 1 and WATER == 'sea': return sea(r)[0]
    if i == len(P) - 1 and WATER == 'weight':  # sea water that its own weight makes denser: rho' = rho g / c^2
        return 1020.0 * np.exp(9.82 * (a - r) / 1450.0 ** 2)
    return 1e3 * val(P[i][1], r / a)
# mass below each radius by Gauss-Legendre
gx, gw = np.polynomial.legendre.leggauss(12)
def shell(i, lo, hi):
    r = (hi + lo) / 2 + (hi - lo) / 2 * gx
    return 4 * np.pi * np.sum(gw * np.array([rho(i, x) * x * x for x in r])) * (hi - lo) / 2
M = [0.0]
for i in range(len(P)): M.append(M[-1] + shell(i, lows[i], tops[i]))
@functools.cache
def g(i, r): return G * (M[i] + shell(i, lows[i], r)) / r ** 2
def moduli(i, r, w2):
    x = r / a; d = rho(i, r); vpv = 1e3 * val(P[i][2], x); vph = 1e3 * val(P[i][3], x) if P[i][3] else vpv
    vsv = 1e3 * val(P[i][4], x); vsh = 1e3 * val(P[i][5], x) if P[i][5] else vsv
    A_, C, L, N = d * vph ** 2, d * vpv ** 2, d * vsv ** 2, d * vsh ** 2
    if i == len(P) - 1 and WATER == 'sea': A_ = C = d * sea(r)[1] ** 2
    if L:
        # the elasticity depends on the frequency as in the same paper
        f = np.log(np.sqrt(w2) / (2 * np.pi)) * 2 / (np.pi * Q[i]); mu = (L + N) / 2 * f
        A_, C, L, N = A_ + 4 / 3 * mu, C + 4 / 3 * mu, L * (1 + f), N * (1 + f)
    return A_, C, val(P[i][6], x) * (A_ - 2 * L), L, N
# units: length a, density D, gravity 4 pi G D a, so that the variables are of like size
D = 5515.0; T2 = 1 / (4 * np.pi * G * D); S0 = D * a * a / T2; g0 = a / T2
def matrix(i, r, n, w2):
    x = r / a; d = rho(i, r) / D; gr = g(i, r) / g0; k = n * (n + 1.0); w = w2 * T2
    A_, C, F, L, N = (m / S0 for m in moduli(i, r, w2))
    if L == 0:
        # y1 y2 y5 y6 with y3 = (g y1 - y2 / rho - y5) / (r w2)
        y3 = np.array([gr, -1 / d, -1.0, 0]) / (x * w); X = np.array([2.0, 0, 0, 0]) - k * y3
        m = np.zeros((4, 4))
        m[0] = np.array([0, 1 / C, 0, 0]) - X / x
        m[1] = k * d * gr / x * y3; m[1][0] += -d * w - 4 * d * gr / x; m[1][3] -= d
        m[2][0] = d; m[2][3] = 1
        m[3] = -d * k / x * y3; m[3][2] += k / x ** 2; m[3][3] -= 2 / x
        return m
    e = np.eye(6); X = 2 * e[0] - k * e[2]
    d1 = (e[1] - F / x * X) / C
    hoop = F * d1 + (A_ - N) / x * X
    m = np.zeros((6, 6)); m[0] = d1
    m[1] = -(d * w + 4 * d * gr / x) * e[0] + k * d * gr / x * e[2] + k / x * e[3] - d * e[5] - 2 / x * (e[1] - hoop)
    m[2] = e[3] / L + (e[2] - e[0]) / x
    m[3] = -d * w * e[2] + d / x * (gr * e[0] - e[4]) - 3 / x * e[3] - hoop / x + N * (k - 2) / x ** 2 * e[2]
    m[4] = d * e[0] + e[5]
    m[5] = -d * k / x * e[2] + k / x ** 2 * e[4] - 2 / x * e[5]
    return m
def grid(n, fine):
    # steps are short against r / n and the thickness of the layer
    start = max(5e3, a * np.exp(-55.0 / (n + 0.5))); out = []
    for i in range(len(P)):
        lo, hi = max(lows[i], start), tops[i]
        if hi <= lo: continue
        edges = [lo]
        while edges[-1] < hi * (1 - 1e-13):
            steps = (240 if i == 1 else 24 if i == len(P) - 1 else 6) / fine
            h = min(fine * edges[-1] / (n + 3), (tops[i] - lows[i]) / steps, hi - edges[-1])
            edges.append(edges[-1] + h if hi - edges[-1] - h > 1 else hi)
        out.append((i, edges))
    return out
c1, c2 = 0.5 - np.sqrt(3) / 6, 0.5 + np.sqrt(3) / 6
def surface(n, w2, cells):
    Y = None
    for i, edges in cells:
        solid = P[i][4] != (0,)
        if Y is None: Y = np.linalg.qr(np.random.default_rng(1).normal(size=(6, 3) if solid else (4, 2)))[0]
        elif solid and Y.shape[0] == 4:
            Z = np.zeros((6, 3)); Z[[0, 1, 4, 5], :2] = Y; Z[2, 2] = 1; Y = Z
        elif not solid and Y.shape[0] == 6:
            Y = (Y @ np.linalg.svd(Y[3:4])[2][1:].T)[[0, 1, 4, 5]]
        for lo, hi in zip(edges, edges[1:]):
            h = (hi - lo) / a; m1, m2 = matrix(i, lo + c1 * (hi - lo), n, w2), matrix(i, lo + c2 * (hi - lo), n, w2)
            # Magnus of the fourth order
            Y = expm(h / 2 * (m1 + m2) + np.sqrt(3) / 12 * h * h * (m2 @ m1 - m1 @ m2)) @ Y
            Y /= np.linalg.norm(Y, axis=0); Y = np.linalg.qr(Y)[0]
    s = Y[3] + (n + 1) * Y[2]
    return (Y[1][0] * s[1] - Y[1][1] * s[0]) / (Y[0][0] * Y[2][1] - Y[0][1] * Y[2][0])
def speed(n, fine=1.0):
    cells = grid(n, fine); k = np.sqrt(n * (n + 1.0)) / a; w0 = np.sqrt(9.82 * k * np.tanh(k * DEPTH))
    # secant from the speed of an ocean on a rigid Earth
    x0, x1 = 0.985 * w0, 0.99 * w0; f0, f1 = surface(n, x0 ** 2, cells), surface(n, x1 ** 2, cells)
    for _ in range(12):
        x0, x1, f0 = x1, x1 - f1 * (x1 - x0) / (f1 - f0), f1
        if abs(x1 / x0 - 1) < 1e-11: break
        f1 = surface(n, x1 ** 2, cells)
    return x1, x1 * a / (n + 0.5)
if __name__ == '__main__':
    if len(sys.argv) > 2:
        for line in open(sys.argv[2]):
            if not line.startswith('#'):
                n, w = line.split()[:2]
                print(n, '%+.2e' % (speed(int(n))[0] / float(w) - 1), flush=True)
        sys.exit()
    orders = list(range(2, 12))
    while orders[-1] < 30000:
        orders.append(round(orders[-1] * 1.08))
    print('# Phase speed of a tsunami in an ocean 4 km deep on an elastic Earth with gravity, computed by tools/modes.py.')
    print('angular_frequency,speed_m_s')
    for n in orders:
        print('%.7g,%.7g' % speed(n), flush=True)
