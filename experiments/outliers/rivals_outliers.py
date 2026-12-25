"""Do other matrix-free methods remove outliers, too?  Problems of outliers.py (300 x 600, bounds active, P_k about 100).
Products until the true relative error is 1e-8 (Algorithm 1: until the CERTIFIED relative gap is 1e-8), median of three instances.
(a) k = 10 outliers of size 1..1e4;  (b) k = 5, 10, 20, 40 outliers of size 1e3;  (c) r with an l1 term.
Every competing method enters with the best of its settings, chosen afterwards for each column (this favours the competitors).
usage: rivals_outliers.py a|b|c [ncg]     writes results/outliers_rivals_<part>.json; ncg: only nonlinear conjugate gradients on the dual, added later, _<part>_ncg.json"""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../../src"), H]
from outliers import Op, problem
from spancut import spancut, Box, rivals as rv
tol, cap, part = 1e-8, 3000, sys.argv[1]

METHODS = {
    "BFGS, all pairs": [(rv.lbfgs_dual, dict(memory=10 ** 6, h0=h, scaled=s)) for h in ("one", "bb") for s in (False, True)],
    "L-BFGS, 30 pairs": [(rv.lbfgs_dual, dict(memory=30, h0=h, scaled=s)) for h in ("one", "bb") for s in (False, True)],
    "L-BFGS-B, 30 pairs": [(rv.lbfgsb, dict(memory=30))],
    "Newton-CG": [(rv.ssn, dict(eta=e, ew=w, recycle=r, warm=v)) for e in (.5, .1) for w in (False, True) for r, v in ((0, 0), (30, 0), (30, 20))]}
for q in (5, 12, 20, 40):
    METHODS["sketch, rank %d" % q] = [(rv.fista, dict(sketch=q, krylov=kr, down=dn)) for kr in (False, True) for dn in (1., .9)]
METHODS["FISTA"] = [(rv.fista, dict(strong=s, down=.9)) for s in (True, False)]
NCG = {"nonlinear CG": [(rv.ncg_dual, dict(beta=h, scaled=s)) for h in ("pr", "fr", "hybrid") for s in (False, True)]}
if sys.argv[2:] == ["ncg"]: METHODS, part = NCG, part + "_ncg"

columns = {"a": [(10, 10. ** e) for e in range(5)], "b": [(k, 1e3) for k in (5, 10, 20, 40)], "c": [(10, 10. ** e) for e in range(5)]}[part[0]]; out = []
for k, fac in columns:
    row = dict(k=k, factor=fac); cnt = {}
    for seed in range(3):
        A, b, mu, l, u, s = problem(seed, k, fac)
        if part == "c":                                                      # l1 term: the same beta for all sizes of the outliers
            A1, b1 = problem(seed, k, 1.)[:2]; r = Box(mu, l, u, beta=.2 * np.abs(A1.T @ b1).max())
            for name, kw in (("full", {}), ("ritz 10+1", dict(window=1, thick=10)), ("window 20", dict(window=20))):
                R = spancut(Op(A), b, mu, l, u, r=r, tols=(tol,), maxsteps=1500, inner=1e-3, **kw); cnt.setdefault(name, []).append(R.solves if R.gap <= tol * R.U else None)
                if name == "full": cnt.setdefault("zeros", []).append(float(np.mean(np.abs(R.x) < 1e-9))); cnt.setdefault("at bounds", []).append(float(np.mean(np.abs(R.x) > .5 - 1e-7)))
            continue
        Fs = spancut(Op(A), b, mu, l, u, tols=(1e-12,), maxsteps=3000, inner=1e-3).U
        for name, kw in (("Algorithm 1, full memory", {}), ("Algorithm 1, 10 Ritz vectors", dict(window=1, thick=10)))[:1 if "ncg" in part else 2]:
            cnt.setdefault(name, []).append(spancut(Op(A), b, mu, l, u, tols=(tol,), maxsteps=3000, inner=1e-3, **kw).solves)
        for name, settings in METHODS.items():
            for i, (fn, kw) in enumerate(settings):
                R = rv.Run(Op(A), b, mu, l, u, Fs, cap=cap, tol=tol)
                try: fn(R, **kw)
                except rv.Done: pass
                except (np.linalg.LinAlgError, FloatingPointError) as ex: print("   ", name, kw, type(ex).__name__)
                cnt.setdefault((name, i), []).append(next((c for c, v in R.err if v <= tol), None))
    med = lambda v: float(np.median([w if w is not None else np.inf for w in v]))
    for key, v in cnt.items():
        name = key if isinstance(key, str) else key[0]; m = med(v)
        if name not in row or row[name] is None or m < row[name]: row[name] = m if np.isfinite(m) else None; 
        if not isinstance(key, str) and row[name] == m: row[name + " setting"] = str(METHODS[name][key[1]][1])
    out.append(row); print({q: v for q, v in row.items() if "setting" not in q}, flush=True)
json.dump(out, open(os.path.join(H, "../../results/outliers_rivals_%s.json" % part), "w"), indent=1)
