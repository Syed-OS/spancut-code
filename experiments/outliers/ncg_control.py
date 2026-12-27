"""Nonlinear conjugate gradients on the dual for the problems of outliers.py, with the bounds and without them (then the function is quadratic and the
method is the conjugate gradient method): products until the true relative error is 1e-8, median of three instances, best of the six settings.
Shows whether the growth with the outliers comes from the bounds or from rounding errors.   usage: ncg_control.py   (prints a table, writes results/outliers_ncg_control.json)"""
import json
import os
import sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../../src"), H]
from outliers import Op, problem                                                              # noqa: E402
from spancut import spancut, rivals as rv                                                     # noqa: E402

SET = [dict(beta=h, scaled=s) for h in ("pr", "fr", "hybrid") for s in (False, True)]
print("k = 10 outliers of size s; median products of three instances, true relative error 1e-8")
OUT = []
for name, box in (("with bounds, about 70 % active", .5), ("without bounds", 1e9)):
    for e in range(5):
        C, A1 = [], []
        for seed in range(3):
            A, b, mu, l, u, s = problem(seed, 10, 10. ** e, box=box)
            R = spancut(Op(A), b, mu, l, u, tols=(1e-12,), maxsteps=3000, inner=1e-3)
            A1.append(spancut(Op(A), b, mu, l, u, tols=(1e-8,), maxsteps=3000, inner=1e-3).solves); row = []
            for kw in SET:
                r = rv.Run(Op(A), b, mu, l, u, R.U, cap=3000, tol=1e-8)
                try:
                    rv.ncg_dual(r, **kw)
                except rv.Done:
                    pass
                row.append(next((c for c, v in r.err if v <= 1e-8), np.inf))
            C.append([float(c) for c in row])
        print("%-32s s = 1e%d   nonlinear CG %6g   Algorithm 1 (certified gap) %4d" % (name, e, np.median(C, 0).min(), np.median(A1)), flush=True)
        OUT.append(dict(bounds=box < 1, factor=10. ** e, ncg=float(np.median(C, 0).min()), alg=float(np.median(A1)), runs=dict(variants=SET, ncg=[[c if np.isfinite(c) else None for c in row] for row in C], alg=[int(a) for a in A1])))
json.dump(OUT, open(os.path.join(H, "../../results/outliers_ncg_control.json"), "w"), indent=1)
