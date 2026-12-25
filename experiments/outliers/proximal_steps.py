"""Do proximal steps keep the insensitivity to outliers?  Problems of outliers.py, iterations to the certified relative gap 1e-8 for three seeds.
usage: proximal_steps.py > results/outliers_proximal.txt      (also writes results/outliers_proximal.json; None: not reached with 1500 iterations)"""
import json
import os
import sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src")]
from outliers import Op, problem                                                                # noqa: E402
from spancut import spancut                                                                     # noqa: E402

CONF = {"full": {}, "full, proximal": dict(prox=True), "10 Ritz, reset 1": dict(window=1, thick=10), "10 Ritz, reset 1 pair, proximal": dict(prox=True, window=1, thick=10)}
out = []
print("iterations (two products each) for three seeds; k singular values enlarged by the factor s")
for k, s in [(10, 10. ** e) for e in range(5)] + [(5, 1e3), (20, 1e3), (40, 1e3)]:
    for name, kw in CONF.items():
        if k > 10 and name == "10 Ritz, reset 1":
            continue                                             # more outliers than Ritz vectors: known from rivals_outliers.py
        it = []
        for seed in range(3):
            A, b, mu, l, u = problem(seed, k, s)[:5]
            r = spancut(Op(A), b, mu, l, u, tols=(1e-8,), maxsteps=1500, inner=1e-3, **kw); it.append(r.steps if r.marks else None)
        print("k %2d  s %5g  %-34s %s" % (k, s, name, it), flush=True); out.append(dict(k=k, s=s, method=name, steps=it))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/outliers_proximal.json"), "w"), indent=1)
