"""Theorem 'no outliers' (Drori-Taylor conjecture): F_N <= (2+p) F_0 prod_{i<N}(1-b_i) <= (2+p) exp(2 s*^2/r) r^N F_0, r=1-s*^2, and r <= 1-sqrt(2/P) for P>=4.
(a) constants: sum_i (s*^2-b_i) <= 2 s*^2, prod (1-b_i)/r^N, r against 1-sqrt(2/P); (b) the bound against the semidefinite values and against runs on random functions."""
import json, os, numpy as np
from scipy.optimize import brentq, minimize
def s_of(P): return brentq(lambda s: P*P*s**4+2*P*s**3-2*P*s-2*P+1, 1e-9, 1., xtol=1e-15, rtol=1e-15)
def bs(P, n):
    b = [P**-.5]; s = 0.
    for i in range(1, n): s = (b[-1]+s)/(1+s); b.append((np.sqrt((1+s)*(2*P-1+s))-s)/P)
    return np.array(b)
prev = 1.
for P in (1.01, 1.5, 2., 3., 3.02, 4., 5., 7., 10., 30., 100., 1e3, 1e4, 1e6, 1e8):
    s = s_of(P); r = 1-s*s; b = bs(P, 4000); S = np.sum(s*s-b); C = np.exp(np.max(np.cumsum(np.log1p(-b)-np.log(r)))) if P < 1e7 else np.nan
    assert s < prev and np.all(b <= s*s+1e-13) and S <= 2*s*s+1e-9; prev = s
    print("P=%9.4g s*=%.5f r=%.6f 1-sqrt(2/P)=%.6f literal conjecture %s | sum(s*^2-b)/(2 s*^2)=%.3f  prod/r^N max %.3f  bound exp(2s^2/r)=%.3g" % (P, s, r, 1-(2/P)**.5, r <= 1-(2/P)**.5, S/(2*s*s), C, np.exp(min(700, 2*s*s/r))))
q = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/worst_case/pep_sdp_nooutlier.json")))
for P, v in q.items(): P = float(P); print("P=%g: semidefinite worst case / bound:" % P, np.round(np.array(v)/((2+1/(P-1))*np.cumprod(1-bs(P, len(v)))), 3))
g = np.random.default_rng(0); w = 0.                      # random f(y)=|y|^2/2 + sum huber-type terms, Hessian between I and P I
for T in range(60):
    n = int(g.integers(4, 16)); P = 10**g.uniform(.3, 3); m = 3*n; M = g.standard_normal((m, n)); M /= np.linalg.norm(M, 2); c = g.standard_normal(m); h = 10**g.uniform(-3, 0, m); L = P-1
    def f(y): z = M@y-c; a = abs(z); return .5*y@y+L*np.sum(np.where(a <= h, z*z/2, h*a-h*h/2)), y+L*M.T@np.clip(z, -h, h)
    o = lambda B, x0: minimize(lambda x: (lambda q: (q[0], B.T@q[1]))(f(B@x)), x0, jac=True, method="BFGS", options=dict(gtol=1e-11, maxiter=3000))
    fs = o(np.eye(n), np.zeros(n)).fun; y = np.zeros(n); V = np.zeros((n, 0)); F0 = f(y)[0]-fs; b = bs(P, n)
    for N in range(1, n):
        d = f(y)[1]; d = d-V@(V.T@d); d = d-V@(V.T@d)
        if np.linalg.norm(d) < 1e-7: break
        V = np.column_stack([V, d/np.linalg.norm(d)]); y = V@o(V, V.T@y).x; F = f(y)[0]-fs
        if F < 1e-9*F0: break
        w = max(w, F/F0/((2+1/(P-1))*np.prod(1-b[:N])))
print("random functions: largest error/bound %.3f (must be <= 1)" % w)
