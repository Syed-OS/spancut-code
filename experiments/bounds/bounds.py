"""Guaranteed against observed iterations on finite element problems.  Guaranteed: smallest N with g_{N+1} <= tol by the theorem, plus one, because the
algorithm tests U_{t+1}-L_t <= g_t in iteration t; g_1 = F(0) - L_1.  super: theorem on superlinear convergence (null: more than K singular values needed);
super_rule: the same for inexact model steps that are stopped by the rule |s_t| <= 0.09 (2 g_t)^(1/2).
  Leading singular values by Lanczos (scipy eigsh on the mass-weighted GG*).
usage: bounds.py PROBLEM MU,MU,... [NUMBER OF SINGULAR VALUES]"""
import os, sys, json, numpy as np
from scipy.sparse.linalg import eigsh, LinearOperator
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import spancut, fem
name, mus = sys.argv[1], [float(a) for a in sys.argv[2].split(",")]; N = 32; out = []
op = fem.make_problem(name, N, N, 1., "smooth", solver="lu")[0]
K = min(int(sys.argv[3]) if len(sys.argv) > 3 else 120, min(op.m, op.n) - 2); s2 = eigsh(LinearOperator((op.n, op.n), matvec=lambda x: op.Gt(op.G(x)), dtype=float), k=K, tol=1e-6, return_eigenvectors=False)[::-1]
for mu in mus:
    _, b, mu, l, u = fem.make_problem(name, N, N, mu, "smooth", noise=.01, solver="lu")[:5]
    r = spancut(op, b, mu, l, u, tols=(1e-2, 1e-4, 1e-6), maxsteps=400); lam = 1 + s2 / mu; k = np.arange(K); g1 = .5 * b @ op.M(b) - r.hist[0][3]
    act = 1. * ((r.x > l + 1e-9) & (r.x < u - 1e-9)); KI = max(1, min(60, int(act.sum()) - 2))
    sI = eigsh(LinearOperator((op.n, op.n), matvec=lambda x: act * op.Gt(op.G(act * x.ravel())), dtype=float), k=KI, tol=1e-6, return_eigenvectors=False)[::-1]
    D = np.r_[0, np.cumsum(np.log(lam))][:K] - k * np.log(lam)
    row = dict(problem=name, mu=mu, free=float(act.mean()), sigma2=s2[:40].tolist(), sigma2_free=sI[:40].tolist(), observed=[a[1] // 2 for a in r.marks])
    for tol in (1e-2, 1e-4, 1e-6):
        lg = np.log(max(1, g1 / (tol * r.U))); f = lambda w: 1 + max(1, int(np.ceil(w.min()))); q = np.flatnonzero(np.cumsum(np.log(1 + mu / s2)) >= lg); q9 = np.flatnonzero(np.cumsum(np.log((s2 + mu) / (s2 + .09 ** 2 * mu))) >= lg)
        row["%g" % tol] = dict(super=int(q[0]) + 2 if len(q) else None, super_rule=int(q9[0]) + 2 if len(q9) else None, new=f(2 * k + .5 + (1 + np.sqrt(1 + 8 * lam)) / 4 * lg), half=f(D / 2 + np.sqrt(lam) * lg), old=f(D + np.sqrt(np.e * lam) * lg), no_deflation=f(.5 + (1 + np.sqrt(1 + 8 * lam[:1])) / 4 * lg), best_k=int(np.argmin(2 * k + (1 + np.sqrt(1 + 8 * lam)) / 4 * lg)))
    lI = 1 + sI / mu; row["free_1e-6_from_1e-2"] = int(np.ceil((2 * np.arange(len(lI)) + .5 + (1 + np.sqrt(1 + 8 * lI)) / 4 * np.log(1e4)).min()))
    out.append(row); print(name, "mu %g free %.2f" % (mu, row["free"]), "observed", row["observed"], {t: row[t] for t in ("0.01", "0.0001", "1e-06")}, "local bound 1e-2->1e-6", row["free_1e-6_from_1e-2"], flush=True)
d = os.path.join(os.path.dirname(__file__), "../../results/bounds"); os.makedirs(d, exist_ok=True); json.dump(out, open(os.path.join(d, name + ".json"), "w"), indent=1)
