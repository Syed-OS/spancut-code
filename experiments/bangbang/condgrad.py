"""Conditional gradient method with exact line search on the bang-bang problems of bangbang.py (one forward and one adjoint solve per iteration).
Certified gap: F(x) - max(lower bounds), lower bound F(x) - <p, x - d> with d the minimizer of <p, .> over the box.  Relative to F(x) as in bangbang.py.
usage: condgrad.py PROBLEM N TARGET [NT]"""
import os, sys, json, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import fem
name, N, kind = sys.argv[1], int(sys.argv[2]), sys.argv[3]; nt = int(sys.argv[4]) if len(sys.argv) > 4 else None; T0 = time.time()
op, b, _, l, u = fem.make_problem(name, N, nt, 1., kind, solver="lu")[:5]; w = (u - l) / 2; c = (u + l) / 2; b = b - op.G(c)
x = np.zeros(op.n); r = -b; L = -np.inf; TOL = [1e-2, 1e-4, 1e-6, 1e-8]; out = {}
for t in range(1, 20001):
    p = op.Gt(r); d = -np.sign(p) * w; F = .5 * r @ op.M(r); L = max(L, F - p @ (x - d)); Gd = op.G(d - x); q = Gd @ op.M(Gd)
    s = min(1., (p @ (x - d)) / q); x = x + s * (d - x); r = r + s * Gd; F = .5 * r @ op.M(r); g = (F - L) / F
    for tol in TOL:
        if g <= tol and "%g" % tol not in out: out["%g" % tol] = t
    if g <= TOL[-1] or time.time() - T0 > 50: break
print(name, N, kind, out, "iterations", t, "final gap %.2e" % g)
json.dump(dict(problem=name, N=N, target=kind, iterations=out, total=t, final=float(g)), open(os.path.join(os.path.dirname(__file__), "../../results/bangbang/condgrad_%s_%d_%s.json" % (name, N, kind)), "w"), indent=1)
