"""Memory study on finite element problems: number of PDE solves to certified relative gaps 1e-2,1e-4,1e-6 for full memory, plain windows,
and Ritz resets with q kept vectors every m iterations; median over three noise seeds (1 percent noise).
usage: memory.py PROBLEM MU [N]"""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import spancut, fem
name, mu = sys.argv[1], float(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 32
CONF = {"full": {}, "window 10": dict(window=10), "window 20": dict(window=20), "ritz 5, every 1": dict(window=1, thick=5), "ritz 5, every 10": dict(window=10, thick=5),
        "ritz 10, every 1": dict(window=1, thick=10), "ritz 10, every 10": dict(window=10, thick=10), "ritz 20, every 1": dict(window=1, thick=20), "ritz 20, every 10": dict(window=10, thick=20)}
out = {c: [] for c in CONF}
for seed in range(3):
    op, b, mu, l, u = fem.make_problem(name, N, N, mu, "smooth" if seed % 2 == 0 else "rough", noise=.01, seed=seed, solver="lu")[:5]
    for c, kw in CONF.items():
        r = spancut(op, b, mu, l, u, tols=(1e-2, 1e-4, 1e-6), maxsteps=400, **kw); m = [a[1] for a in r.marks]; out[c].append(m + [None] * (3 - len(m)))
        if c == "full": act = float(np.mean((r.x <= l + 1e-9) | (r.x >= u - 1e-9)))
res = dict(problem=name, N=N, mu=mu, n=int(op.n), m=int(op.m), decided=act, solves=out)
print(name, mu, "n", op.n, "at bounds %.2f" % act); [print("  %-18s" % c, out[c]) for c in CONF]
d = os.path.join(os.path.dirname(__file__), "../../results/memory"); os.makedirs(d, exist_ok=True); json.dump(res, open(os.path.join(d, "%s_%d_%g.json" % (name, N, mu)), "w"), indent=1)
