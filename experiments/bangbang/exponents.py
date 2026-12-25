"""Bang-bang model problem on (0,1) with prescribed exponent kappa: p*(w) = sign(w-1/2)|w-1/2|^(1/kappa), so |{|p*|<=s}| = 2 s^kappa, and x* = -sign(p*).
G x = (<p*,x>, K x) with the integration operator K (squared singular values ~ k^-2, a = 2); y* = (1,0), b = G x* - y*.
Certified gap against iterations (one product with G and one with G* each): continuation scheme of Theorem zero and conditional gradient with exact line search.
Slopes are fitted between gaps 1e-3 and the last one above 1e-11, relative to F(0).
usage: exponents.py KAPPA [N]      KAPPA = 1, 0.5, 0.3333"""
import os, sys, json, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import spancut, Memory
kap, n = float(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 20000; T0 = time.time(); h = 1 / n; w = (np.arange(n) + .5) * h
ps = np.sign(w - .5) * abs(w - .5) ** (1 / kap)


class Op:                                                     # variables scaled by sqrt(h): Euclidean norm = L2 norm
    m, n, cnt = n + 1, n, 0
    def G(s, x): s.cnt += 1; return np.r_[np.sqrt(h) * (ps @ x), h * (np.cumsum(x) - .5 * x)]
    def Gt(s, y): s.cnt += 1; z = y[1:]; return np.sqrt(h) * ps * y[0] + h * (np.cumsum(z[::-1])[::-1] - .5 * z)


op = Op(); B = np.full(n, np.sqrt(h)); xs = -np.sign(ps) * B; e = np.zeros(n + 1); e[0] = 1.; b = op.G(xs) - e; R2 = 1.; F0 = lambda x: .5 * np.sum((op.G(x) - b) ** 2); Fs = F0(xs); f0 = F0(np.zeros(n)); assert abs(Fs - .5) < 1e-12
def dual(y): return -.5 * (y @ y) - y @ b - B @ abs(op.Gt(y))
sc = []; x = np.zeros(n); mem = Memory(op); nu = 2 * f0 / 3.5; tot = 0
while time.time() - T0 < 25 and tot < 400:
    r = spancut(op, b, nu, -B, B, tols=(.5 * nu * R2,), relative=False, mem=mem, x0=x, maxsteps=400, inner=1e-3); x = r.x; tot += r.steps; sc.append((tot, (F0(x) - dual(r.y)) / f0)); nu /= 4
    if sc[-1][1] < 1e-11: break
cg = []; x = np.zeros(n); r = -b; L = -np.inf; T1 = time.time()
for t in range(1, 20001):
    p = op.Gt(r); d = -np.sign(p) * B; F = .5 * r @ r; L = max(L, F - p @ (x - d)); Gd = op.G(d - x); s = min(1., (p @ (x - d)) / (Gd @ Gd)); x = x + s * (d - x); r = r + s * Gd; cg.append((t, (.5 * r @ r - L) / f0))
    if cg[-1][1] < 1e-11 or time.time() - T1 > 20: break
def slope(a):
    a = np.array([q for q in a if 1e-11 < q[1] < 1e-3]); return float(np.polyfit(np.log(a[:, 0]), np.log(a[:, 1]), 1)[0]) if len(a) > 2 else None
def first(a, tol): return next((q[0] for q in a if q[1] <= tol), None)
a = 2; pred = [1 / (1 - kap) if kap < 1 else None, 2 * (a + 2) / (2 - kap)]
print("kappa", kap, "exponents: conditional gradient bound", pred[0], "decay bound", pred[1], "| slopes scheme", slope(sc), "cond. grad.", slope(cg))
for tol in (1e-3, 1e-5, 1e-7, 1e-9): print("   tol %g: scheme %s, cond. grad. %s" % (tol, first(sc, tol), first(cg, tol)))
json.dump(dict(kappa=kap, n=n, scheme=[(i, float(g)) for i, g in sc], condgrad=[(i, float(g)) for i, g in cg if i < 30 or i % 10 == 0], slopes=[slope(sc), slope(cg)], tol={"%g" % q: [first(sc, q), first(cg, q)] for q in (1e-3, 1e-5, 1e-7, 1e-9)}), open(os.path.join(os.path.dirname(__file__), "../../results/bangbang/exponents_%g.json" % kap), "w"))
