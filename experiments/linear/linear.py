"""Linear systems (mu I + G G*) y = -mu b, i.e. r = mu/2 |x|^2: conjugate gradients in floating point against the subspace method with full memory and
with q = 10 Ritz vectors reset at every step.  k = 10 outliers between F/100 and F times the rest, remaining condition number 100."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import spancut


class Op:
    def __init__(s, d): s.d = d; s.m = s.n = len(d); s.cnt = 0
    def G(s, x): s.cnt += 1; return s.d * x
    def Gt(s, y): s.cnt += 1; return s.d * y


out, n, k, tol = [], 1000, 10, 1e-8; mu = 1 / 99.
for F in (1e0, 1e2, 1e4, 1e6, 1e8, 1e10):
    rows = []
    for seed in range(3):
        g = np.random.default_rng(seed); s2 = np.r_[F * np.logspace(-2 if F > 1e2 else 0, 0, k)[::-1], np.sort(g.random(n - k))[::-1]]; s2[k] = 1; d = np.sqrt(s2); A = 1 + s2 / mu; b = g.standard_normal(n); ys = -b / A; e0 = ys @ (A * ys)
        y = 0 * b; r = -b - A * y; p = r; N = 0                    # conjugate gradients, error in the energy norm
        while (y - ys) @ (A * (y - ys)) > tol * e0 and N < 20000:
            q = A * p; a = (r @ r) / (p @ q); y = y + a * p; rn = r - a * q; p = rn + (rn @ rn) / (r @ r) * p; r = rn; N += 1
        row = dict(cg=N); Ls = .5 * e0
        for c, kw in (("full", {}), ("ritz", dict(window=1, thick=10))):
            res = spancut(Op(d), b, mu, np.full(n, -np.inf), np.full(n, np.inf), tols=(tol * 1e-3,), relative=True, maxsteps=1500, inner=1e-6, **kw)
            row[c] = next((i + 1 for i, h in enumerate(res.hist) if Ls - h[3] <= tol * Ls), None)
        rows.append(row)
    out.append(dict(outliers=F, **{c: float(np.median([r[c] or np.nan for r in rows])) for c in rows[0]})); print(out[-1], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "../../results/linear.json"), "w"), indent=1)
