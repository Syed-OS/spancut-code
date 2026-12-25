"""Projected gradients with spectral step lengths (`rivals.spg`) on the 35 problems of compare.py.
They were added after the comparison with the 93 settings and are reported separately.
usage: spectral.py run PART PARTS   (writes results/rivals/spectral_PART.json)   |   spectral.py table   (results/rivals/spectral.txt)"""
import glob
import json
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import problem, first, short, rv, PROBLEMS, TOLS  # noqa: E402
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/rivals")
SETTINGS = {"SPG %s %s" % (s, "exact" if not p else "past%d" % p): dict(step=s, past=p) for s in ("bb1", "bb2", "abbmin") for p in (10, 0)}


def run(k, K):
    D = {}
    for i in range(k, len(PROBLEMS), K):
        name, (op, b, mu, l, u) = problem(i)
        Fs = json.load(open(os.path.join(OUT, name.replace(" ", "_") + ".json")))["Fstar"]; D[name] = {}
        for s, kw in SETTINGS.items():
            R = rv.Run(op, b, mu, l, u, Fs)
            try:
                rv.spg(R, **kw)
            except rv.Done:
                pass
            D[name][s] = dict(true=first(R.err), gap=first(R.gap), best=R.best, used=R.cnt, err=short(R.err), cert=short(R.gap))
            print("%-26s %-18s true %-18s gap %s" % (name, s, D[name][s]["true"], D[name][s]["gap"]), flush=True)
        json.dump(D, open(os.path.join(OUT, "spectral_%d.json" % k), "w"))


def table():
    """products relative to Algorithm 2 with full memory (`SpanCut prox`) and to the best fixed setting of all 93, geometric means"""
    D = {}
    [D.update(json.load(open(f))) for f in sorted(glob.glob(os.path.join(OUT, "spectral_[0-9]*.json")))]
    M = {p: json.load(open(os.path.join(OUT, p.replace(" ", "_") + ".json")))["methods"] for p in D}
    val = lambda x: 2000 if x is None else x                          # noqa: E731
    gm = lambda a: float(np.exp(np.mean(np.log(a))))                  # noqa: E731
    print("Projected gradients with spectral step lengths: products divided by those of Algorithm 2 with full memory, geometric means over %d problems" % len(D))
    print("for the true errors and the certified gaps 1e-2, 1e-4, 1e-6 (a failure enters with 2000 products); failures; problems on which the setting needs fewer products")
    print("than Algorithm 2; problems on which it needs fewer than every one of the 93 settings of compare.py")
    A = {(s, w): np.array([[val(D[p][s][w][j]) for j in range(3)] for p in D], float) for s in SETTINGS for w in ("true", "gap")}
    ref = {w: np.array([[val(M[p]["SpanCut prox"][w][j]) for j in range(3)] for p in D], float) for w in ("true", "gap")}
    riv = {w: np.array([[min(val(v[w][j]) for k, v in M[p].items() if "SpanCut" not in k) for j in range(3)] for p in D], float) for w in ("true", "gap")}
    for g, sel in (("all", lambda p: True), ("boundary control", lambda p: p.startswith("par_bdry"))):
        i = np.array([sel(p) for p in D]); print("\n%s, %d problems" % (g, i.sum()))
        for s in SETTINGS:
            q = np.c_[A[s, "true"] / ref["true"], A[s, "gap"] / ref["gap"]][i]; r = np.c_[A[s, "true"] / riv["true"], A[s, "gap"] / riv["gap"]][i]; a = np.c_[A[s, "true"], A[s, "gap"]][i]
            print("%-18s" % s, *("%5.2f" % gm(q[:, j]) for j in range(6)), "  failures", (a >= 2000).sum(0), " fewer than Algorithm 2", (q < 1).sum(0), " fewer than all 93", (r < 1).sum(0))


if __name__ == "__main__":
    run(int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] == "run" else table()
