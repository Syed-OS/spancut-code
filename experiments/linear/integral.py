"""Tikhonov regularization (mu I + G G*) y = -mu b for five standard discretized integral equations of the first kind (test problems shaw, gravity, phillips,
deriv2, heat of Hansen's Regularization Tools; midpoint rule, n = 1000, norm of G scaled to 1, relative noise 1e-3).
Iterations until D* - D(y) <= 1e-8 (D* - D(0)) (squared energy norm of the error): conjugate gradients, subspace method with full memory, q Ritz vectors with a
reset at every step (at most q+4 vectors), and the guarantees of Theorems main and mem for the same error: smallest N + 1 with 2 (D* - L_1) R_k(N) <= 1e-8 (D* - D(0))
(ratedual, both forms of R_k), and with memrate (from g_1 = F(0) - L_1) or memfree for the certified gap, which is at least D* - L_{N+1}.
Without arguments all problems (about two minutes) -> results/integral.json; with names, only these."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import spancut


class Op:
    def __init__(s, A): s.A = A; s.m, s.n = A.shape; s.cnt = 0
    def G(s, x): s.cnt += 1; return s.A @ x
    def Gt(s, y): s.cnt += 1; return s.A.T @ y


def matrix(name, n):
    t = (np.arange(n) + .5) / n; S, T = np.meshgrid(t, t, indexing="ij")
    if name == "shaw":
        a = -np.pi / 2 + np.pi * t; S, T = np.meshgrid(a, a, indexing="ij"); u = np.pi * (np.sin(S) + np.sin(T)); return (np.cos(S) + np.cos(T)) ** 2 * np.sinc(u / np.pi) ** 2, 2 * np.exp(-6 * (a - .8) ** 2) + np.exp(-2 * (a + .5) ** 2)
    if name == "gravity": return .25 / (.0625 + (S - T) ** 2) ** 1.5, np.sin(np.pi * t) + .5 * np.sin(2 * np.pi * t)
    if name == "phillips":
        f = lambda x: np.where(abs(x) < 3, 1 + np.cos(np.pi * x / 3), 0.); a = -6 + 12 * t; return f(a[:, None] - a[None]), f(a)
    if name == "deriv2": return np.where(S < T, S * (T - 1), T * (S - 1)), t
    if name == "heat":
        d = S - T + .5 / n; k = np.where(d > 0, np.maximum(d, 1e-12) ** -1.5 / (2 * np.sqrt(np.pi)) * np.exp(-1 / (4 * np.maximum(d, 1e-12))), 0.); return k, np.where(t < .5, np.sin(2 * np.pi * t) ** 2, 0.)


TH = lambda P: (1 + np.sqrt(1 + 8 * P)) / 4                 # time constant Theta_k of the theorems

if __name__ == "__main__":
    out, n, tol = [], 1000, 1e-8; ONLY = sys.argv[1:] or ["shaw", "gravity", "phillips", "deriv2", "heat"]
    for name in ONLY:
        A, x = matrix(name, n); U, s, Vt = np.linalg.svd(A); A = A / s[0]; s = s / s[0]; b = A @ x; g = np.random.default_rng(0); e = g.standard_normal(n); b = b + 1e-3 * np.linalg.norm(b) / np.linalg.norm(e) * e
        for mu in (1e-4, 1e-6, 1e-8):
            lam = 1 + s ** 2 / mu; H = lambda y: y + A @ (A.T @ y) / mu; ys = -U @ ((U.T @ b) / lam); E0 = .5 * (ys @ H(ys)); D = lambda y: .5 * (y - ys) @ H(y - ys)
            y = 0 * b; r = -b; p = r; N = 0
            while D(y) > tol * E0 and N < 3000:
                q = H(p); a = (r @ r) / (p @ q); y = y + a * p; rn = r - a * q; p = rn + (rn @ rn) / (r @ r) * p; r = rn; N += 1
            row = dict(problem=name, mu=mu, cg=N); K = np.arange(300); P = lam[:300]; cl = lambda v: int(np.ceil(v)) + 1
            L1 = .5 * (b @ b) ** 2 / (b @ H(b)); g1 = .5 * b @ b - L1; E1 = E0 - L1                     # D(0) = 0, D* = E0, L_1 = max D on span(b)
            LL = np.log(2 * E1 / (tol * E0)); C2 = np.r_[0, np.cumsum(np.log(lam))][:300] - K * np.log(P)   # C2 = 2 C_k
            row["main"] = cl(min(np.min(2 * K + .5 + TH(P) * LL), np.min(C2 / 2 + np.sqrt(P) * LL)))
            for q in (0, 5, 10, 20):
                rho = np.r_[0, s[q] ** 2 / s[:q] ** 2]; k = np.flatnonzero(rho < .5); w = 1 - 2 * rho[k]; T = TH(lam[k])
                row["mem%d" % q] = cl(min(np.min((2 * k + .5 + T * np.log(g1 / (tol * E0))) / w), np.min((2 * k + 2.5 + T * np.log(2 * (k + 1) * lam[k] * E1 / (w * tol * E0))) / w)))
            inf = np.full(n, np.inf)
            for c, kw in (("full", {}), ("q0", dict(window=1, thick=0)), ("q5", dict(window=1, thick=5)), ("q10", dict(window=1, thick=10)), ("q20", dict(window=1, thick=20))):
                Ls = -.5 * b @ b + 0.; Ds = -(.5 * ys @ ys + ys @ b + .5 * np.sum((A.T @ ys) ** 2) / mu)
                res = spancut(Op(A), b, mu, -inf, inf, tols=(tol * 1e-3,), relative=True, maxsteps=1500, inner=1e-6, **kw)
                row[c] = next((i + 1 for i, h in enumerate(res.hist) if Ds - h[3] <= tol * E0), None)
            out.append(row); print({a: (round(v, 1) if isinstance(v, float) and v > 1 else v) for a, v in row.items()}, flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "../../results/integral%s.json" % ("_" + "_".join(sys.argv[1:]) if sys.argv[1:] else "")), "w"), indent=1)
