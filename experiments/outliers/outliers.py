"""Outlier insensitivity: k = 10 singular values of G are multiplied by a growing factor; box constraints stay active.
Iterations to a certified relative gap of 1e-8 for full memory, plain window, Ritz resets, and FISTA with adaptive restart (true error), against the bounds."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import spancut, Box


class Op:
    def __init__(s, A): s.A = A; s.m, s.n = A.shape; s.cnt = 0
    def G(s, x): s.cnt += 1; return s.A @ x
    def Gt(s, y): s.cnt += 1; return s.A.T @ y


def fista(op, b, r, L, F, tol, maxit=20000):
    x = z = np.clip(np.zeros(op.n), r.l, r.u); t = 1.0
    for i in range(1, maxit + 1):
        q = op.Gt(op.G(z) - b); xn = np.clip((L * z - q) / (L + r.mu), r.l, r.u)
        if (z - xn) @ (xn - x) > 0: t = 1.0
        tn = (1 + np.sqrt(1 + 4 * t * t)) / 2; z = xn + (t - 1) / tn * (xn - x); x, t = xn, tn
        R = op.A @ x - b
        if .5 * R @ R + r(x) - F <= tol * F: return i
    return maxit


def problem(seed, k, fac, m=300, n=600, P=100., box=.5):
    g = np.random.default_rng(seed); s = np.r_[np.full(k, fac), np.ones(m - k) * (1 - .5 * np.arange(m - k) / (m - k))]
    U = np.linalg.qr(g.standard_normal((m, m)))[0]; W = np.linalg.qr(g.standard_normal((n, m)))[0]
    A = U * s @ W.T; mu = 1 / (P - 1); xs = g.standard_normal(n); b = A @ xs + .1 * g.standard_normal(m) * 1.0
    return A, b, mu, -np.full(n, box), np.full(n, box), s


if __name__ == "__main__":
    k, out, tol = 10, [], 1e-8
    for e in (0, 1, 2, 3, 4):
        rows = []
        for seed in range(3):
            A, b, mu, l, u, s = problem(seed, k, 10. ** e); lam = 1 + s ** 2 / mu; row = {}
            for name, kw in (("full", {}), ("window 10", dict(window=10)), ("window 40", dict(window=40)), ("ritz 10+1", dict(window=1, thick=10)), ("ritz 10+10", dict(window=10, thick=10)), ("ritz 5+10", dict(window=10, thick=5))):
                r = spancut(Op(A), b, mu, l, u, tols=(tol,), maxsteps=3000, inner=1e-3, **kw); row[name] = r.steps
                if name == "full": F = r.L; g1 = (r.hist[0][2] - r.hist[0][3]) / F; act = np.mean((r.x <= l + 1e-6) | (r.x >= u - 1e-6))
            lg = np.log(max(g1, 1) / tol); K = np.arange(60); D = np.r_[0, np.cumsum(np.log(lam[:60]))][:60] - K * np.log(lam[:60])
            row["bound 2k"] = float(np.min(2 * K + .5 + (1 + np.sqrt(1 + 8 * lam[:60])) / 4 * lg)); row["bound D_k/2"] = float(np.min(D / 2 + np.sqrt(lam[:60]) * lg))
            row["fista"] = fista(Op(A), b, Box(mu, l, u), lam[0] * mu, F, tol, 20000) if e <= 2 else None
            row["active"] = float(act); rows.append(row)
        med = {q: (float(np.median([w[q] for w in rows])) if rows[0][q] is not None else None) for q in rows[0]}; out.append(dict(factor=10. ** e, **med)); print(out[-1], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "../../results/outliers.json"), "w"), indent=1)
