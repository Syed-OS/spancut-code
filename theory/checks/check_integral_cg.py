"""Conjugate gradients with complete reorthogonalization on the problems of experiments/linear/integral.py: must agree with the full-memory column of results/integral.json."""
import os, sys, json, re, numpy as np
H0 = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H0, "../../experiments/linear/integral.py")).read()
ns = {"np": np}; exec(src[src.index("def matrix"):src.index("out, n, tol")], ns); ref = {(r["problem"], r["mu"]): r["full"] for r in json.load(open(os.path.join(H0, "../../results/integral.json")))}
n, tol, bad = 1000, 1e-8, 0
for name in sys.argv[1:] or ["shaw", "gravity", "phillips", "deriv2", "heat"]:
    A, x = ns["matrix"](name, n); U, s, Vt = np.linalg.svd(A); A = A / s[0]; s = s / s[0]; b = A @ x; g = np.random.default_rng(0); e = g.standard_normal(n); b = b + 1e-3 * np.linalg.norm(b) / np.linalg.norm(e) * e
    for mu in (1e-4, 1e-6, 1e-8):
        lam = 1 + s ** 2 / mu; H = lambda y: y + A @ (A.T @ y) / mu; ys = -U @ ((U.T @ b) / lam); E0 = .5 * ys @ H(ys)
        V = [b / np.linalg.norm(b)]; HV = [H(V[0])]
        for N in range(1, 200):
            Q = np.array(V); K = Q @ np.array(HV).T; y = -np.linalg.solve(.5 * (K + K.T), Q @ b) @ Q; d = y - ys
            if .5 * d @ H(d) <= tol * E0: break
            w = HV[-1].copy()
            for _ in range(3): w -= Q.T @ (Q @ w)
            V.append(w / np.linalg.norm(w)); HV.append(H(V[-1]))
        bad += abs(N - ref[name, mu]) > 1; print(name, mu, "reorthogonalized", N, "stored", ref[name, mu], flush=True)
print("deviations of more than one iteration:", bad)
