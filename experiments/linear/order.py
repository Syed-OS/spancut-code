"""Influence of rounding errors on the numbers of integral.py: the same problem (shaw, mu = 1e-6) with the control variables in 12 random orders.
In exact arithmetic the order has no influence.  Prints the numbers of iterations and writes results/integral_order.json (about ten seconds)."""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../src"))
from integral import Op, matrix
from spancut import spancut
n, mu, tol, out = 1000, 1e-6, 1e-8, {}
A, x = matrix("shaw", n); A = A / np.linalg.svd(A, compute_uv=False)[0]; b = A @ x; e = np.random.default_rng(0).standard_normal(n); b = b + 1e-3 * np.linalg.norm(b) / np.linalg.norm(e) * e
U, s, _ = np.linalg.svd(A); E0 = .5 * np.sum((U.T @ b) ** 2 / (1 + s ** 2 / mu)); inf = np.full(n, np.inf)              # D* - D(0)
for c, kw in (("full", {}), ("q0", dict(window=1, thick=0)), ("q5", dict(window=1, thick=5)), ("q10", dict(window=1, thick=10)), ("q20", dict(window=1, thick=20))):
    out[c] = []
    for p in range(12):
        r = spancut(Op(A[:, np.random.default_rng(p + 1).permutation(n)]), b, mu, -inf, inf, tols=(tol * 1e-3,), maxsteps=1500, inner=1e-6, **kw)
        out[c].append(next((i + 1 for i, h in enumerate(r.hist) if E0 - h[3] <= tol * E0), None))
    print(c, out[c], flush=True)
json.dump(out, open(os.path.join(H, "../../results/integral_order.json"), "w"), indent=1)
