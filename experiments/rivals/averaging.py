"""Primal averaging: x-hat minimizes F over the convex hull of itself and the last j iterates (no products), on the problems of compare.py.
usage: averaging.py run PART PARTS   (writes results/rivals/averaging_PART.json)   |   averaging.py table"""
import json, os, sys, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import problem, PROBLEMS, TOLS, first
from spancut import spancut
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/rivals")
CONF = {"%s, hull %d" % (n, j): dict(hull=j, **kw) for n, kw in (("full", {}), ("w5 t10", dict(window=5, thick=10)), ("w1 t10", dict(window=1, thick=10))) for j in (0, 5, 10)}
if sys.argv[1] == "run":
    k, K = int(sys.argv[2]), int(sys.argv[3]); D = {}
    for i in range(k, len(PROBLEMS), K):
        name, (op, b, mu, l, u) = problem(i); Fs = json.load(open(os.path.join(OUT, name.replace(" ", "_") + ".json")))["Fstar"]; D[name] = {}
        for c, kw in CONF.items():
            r = spancut(op, b, mu, l, u, tols=TOLS, maxsteps=500, **kw)
            D[name][c] = dict(true=first([(h[0], (h[2] - Fs) / Fs) for h in r.hist]), gap=first([(h[0], (h[2] - h[3]) / h[2]) for h in r.hist]), sec=r.hist[-1][1])
        print(name, {c: D[name][c]["true"] for c in CONF}, flush=True)
    json.dump(D, open(os.path.join(OUT, "averaging_%d.json" % k), "w"), indent=1)
else:
    D = {}; [D.update(json.load(open(f))) for f in sorted(glob.glob(os.path.join(OUT, "averaging_[0-9]*.json")))]; print(len(D), "problems")
    ref = {p: json.load(open(os.path.join(OUT, p.replace(" ", "_") + ".json")))["methods"] for p in D}; val = lambda x: 2000 if x is None else x
    fam = [m for m in next(iter(ref.values())) if not m.startswith("SpanCut")]
    for kind in ("true", "gap"):
        print("--", kind, ": geometric mean relative to full, hull 0 | problems on which some competing setting is faster | mean factor of the best competing setting per problem")
        for c in CONF:
            q = [np.exp(np.mean([np.log(val(D[p][c][kind][t]) / val(D[p]["full, hull 0"][kind][t])) for p in D])) for t in range(3)]
            best = {p: [min(val(ref[p][m][kind][t]) for m in fam) for t in range(3)] for p in D}
            w = [sum(best[p][t] < val(D[p][c][kind][t]) for p in D) for t in range(3)]; f = [np.exp(np.mean([np.log(best[p][t] / val(D[p][c][kind][t])) for p in D])) for t in range(3)]
            print("%-16s" % c, np.round(q, 3), w, np.round(f, 2), "seconds %.1f" % sum(D[p][c]["sec"] for p in D))
