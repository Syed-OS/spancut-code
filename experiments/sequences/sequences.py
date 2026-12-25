"""Sequences with one operator: M problems with changing targets, bounds and mu (random order in [mu/10, 10 mu]).
Number of PDE solves, cold start against a memory that is passed on (full, or q Ritz vectors kept).
usage: sequences.py PROBLEM MU TOL"""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import spancut, fem, Memory
name, mu, tol = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); N, M = 32, 15
op, b0, _, l, u = fem.make_problem(name, N, N, mu, "smooth", solver="lu")[:5]; b1 = fem.make_problem(name, N, N, mu, "rough", solver="lu")[1]
g = np.random.default_rng(1); probs = []
for i in range(M):
    e = g.standard_normal(op.m); a = g.uniform(-.3, 1, 2); b = a[0] * b0 + a[1] * b1; b = b + .01 * e * np.linalg.norm(b) / np.linalg.norm(e)
    probs.append((b, mu * 10 ** g.uniform(-1, 1), l * 1.0, u * g.uniform(.5, 1.5)))
out = {}
for c, kw in (("cold", None), ("passed on, full", {}), ("passed on, 10 Ritz", dict(window=10, thick=10)), ("passed on, 20 Ritz", dict(window=10, thick=20)), ("passed on, 40 Ritz", dict(window=10, thick=40))):
    mem = Memory(op); row = []
    for b, m, lo, hi in probs:
        r = spancut(op, b, m, lo, hi, tols=(tol,), maxsteps=600, **(kw or {}), **({} if kw is None else dict(mem=mem))); row.append(r.solves); assert r.gap <= tol
    out[c] = row; print("%-20s total %5d  %s" % (c, sum(row), row), "stored", mem.k, flush=True)
d = os.path.join(os.path.dirname(__file__), "../../results/sequences"); os.makedirs(d, exist_ok=True); json.dump(dict(problem=name, mu=mu, tol=tol, mus=[p[1] for p in probs], solves=out), open(os.path.join(d, "%s_%g_%g.json" % (name, mu, tol)), "w"), indent=1)
