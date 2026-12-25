"""The model step as a certificate for another method: L-BFGS-B (scipy, 30 pairs, no scaling) computes G*(G x_i - b) for its iterates x_i, so D can be maximized over the
span of its residuals without further products.  Compared with the gap that the method has anyway (best dual value D(G x_i - b), best primal value).
usage: span_certificate.py run PART PARTS   (writes results/rivals/span_certificate_PART.json)   |   span_certificate.py table"""
import glob
import json
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import problem, PROBLEMS, TOLS  # noqa: E402
from spancut import core  # noqa: E402
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/rivals")


class Stop(Exception):
    pass


def run(op, b, mu, l, u, Fs, cap=1000, m=30):
    from scipy.optimize import fmin_l_bfgs_b
    M = getattr(op, "M", lambda v: v)
    mem, st = core.Memory(op), dict(cnt=0, U=np.inf, L=-np.inf, S=-np.inf, c=np.zeros(0))
    model, nb, hist = core.Model(mem, core.Box(mu, l, u)), np.sqrt(b @ M(b)), []

    def f(x):
        x = np.clip(x, l, u)
        r = (op.G(x) if x.any() else 0.) - b
        st["cnt"] += int(x.any())
        F = .5 * r @ M(r) + .5 * mu * x @ x
        st["U"] = min(st["U"], F)
        mem.add(r)                                                    # one product with G*; G*r is a combination of the stored products
        st["cnt"] += 1
        q = mem.coef(r) @ mem.P[:mem.k]
        z = np.clip(-q / mu, l, u)
        st["L"] = max(st["L"], -.5 * r @ M(r) - r @ M(b) + .5 * mu * z @ z + q @ z)
        if (st["U"] - st["S"]) / st["U"] > TOLS[-1]:
            c = np.r_[st["c"], np.zeros(mem.k - len(st["c"]))]
            gap = st["U"] - st["S"] if np.isfinite(st["S"]) else 1e-2 * st["U"]
            st["c"], _, Lt, _ = model.solve(mem.coef(b), c, max(3e-2 * np.sqrt(2 * max(gap, 0)), 1e-13 * nb), .3 * np.sqrt(2 * max(gap, 0)))
            st["S"] = max(st["S"], Lt, st["L"])
        hist.append((st["cnt"], (st["U"] - Fs) / Fs, (st["U"] - st["L"]) / st["U"], (st["U"] - st["S"]) / st["U"]))
        if hist[-1][2] <= TOLS[-1] or st["cnt"] >= cap:
            raise Stop
        return F, q + mu * x
    x = np.clip(np.zeros(op.n), l, u)
    try:
        while True:
            x = fmin_l_bfgs_b(f, x, bounds=np.c_[l, u], m=m, factr=0, pgtol=0, maxfun=10 ** 6, maxiter=10 ** 6)[0]
    except Stop:
        pass
    return {k: [next((h[0] for h in hist if h[j] <= t), None) for t in TOLS] for j, k in ((1, "true"), (2, "own"), (3, "span"))}


if sys.argv[1] == "run":
    k, K = int(sys.argv[2]), int(sys.argv[3])
    D = {}
    for i in range(k, len(PROBLEMS), K):
        name, (op, b, mu, l, u) = problem(i)
        D[name] = run(op, b, mu, l, u, json.load(open(os.path.join(OUT, name.replace(" ", "_") + ".json")))["Fstar"])
        print(name, D[name], flush=True)
        json.dump(D, open(os.path.join(OUT, "span_certificate_%d.json" % k), "w"), indent=1)
else:
    D = {}
    [D.update(json.load(open(f))) for f in sorted(glob.glob(os.path.join(OUT, "span_certificate_[0-9]*.json")))]
    M = {p: json.load(open(os.path.join(OUT, p.replace(" ", "_") + ".json")))["methods"] for p in D}
    val = lambda x: 2000 if x is None else x                          # noqa: E731
    gm = lambda a: float(np.exp(np.mean(np.log(a))))                  # noqa: E731
    print(len(D), "problems; geometric means for the gaps 1e-2, 1e-4, 1e-6")
    for a, b, t in (("own", "span", "own gap / span"), ("own", "true", "own gap / true error"), ("span", "true", "span / true error")):
        q = np.array([[val(D[p][a][j]) / val(D[p][b][j]) for j in range(3)] for p in D])
        print("%-22s" % t, [round(gm(q[:, j]), 2) for j in range(3)], "smallest and largest", q.min(0).round(2), q.max(0).round(2))
    q = np.array([[val(D[p]["span"][j]) / val(M[p]["SpanCut full"]["gap"][j]) for j in range(3)] for p in D])
    print("L-BFGS-B with span / SpanCut full", [round(gm(q[:, j]), 2) for j in range(3)], "faster in", (q < 1).sum(0), "of", len(q))
