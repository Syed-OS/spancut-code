"""General smooth functions: f(y) = 1/2|y|^2 + sum_i log(1+exp(-s_i <c_i,y>)), I <= Hessian <= I + C'C/4, ten large singular values of C enlarged by F.
Exact minimization over the span of all gradients (Newton on the coefficients, using stored products C V) against L-BFGS and nonlinear CG (scipy).
and against a line-search Newton-CG method (best of four forcing rules, chosen afterwards for each instance; one Hessian-vector product also needs C and C').
Counted: pairs of products with C and C' until f - min f <= 1e-8 (f(0) - min f)."""
import os, sys, json, numpy as np
from scipy.optimize import minimize
from scipy.special import expit
k, n, N, P = 10, 400, 1500, 100.


def setup(F, seed):
    g = np.random.default_rng(seed); s2 = 4 * (P - 1) * np.r_[F * np.logspace(-1 if F > 1 else 0, 0, k)[::-1], np.linspace(1, .3, n - k)]
    C = np.linalg.qr(g.standard_normal((N, n)))[0] * np.sqrt(s2) @ np.linalg.qr(g.standard_normal((n, n)))[0].T
    s = np.sign(C @ g.standard_normal(n) / np.sqrt(np.mean((C) ** 2) * n) + 1.0 * g.standard_normal(N)); C = C * s[:, None]
    f = lambda y, z: .5 * y @ y + np.sum(np.logaddexp(0, -z)); return C, f, 1 + s2 / 4


def subspace(C, f, tol, fs=None, maxit=400):
    N, n = C.shape; y = np.zeros(n); z = C @ y; r = y - C.T @ expit(-z); V = np.zeros((n, 0)); Z = np.zeros((N, 0)); c = np.zeros(0); H = []; inner = 0
    for t in range(maxit):
        for _ in range(2): r = r - V @ (V.T @ r)
        d = np.linalg.norm(r); 
        if d < 1e-11: break
        V = np.c_[V, r / d]; Z = np.c_[Z, C @ V[:, -1]]; c = np.r_[c, 0.]
        for _ in range(60):                                       # Newton with step halving on the coefficients
            z = Z @ c; w = expit(-z); gr = c - Z.T @ w
            if np.linalg.norm(gr) < 1e-3 * min(d, 1) * 1e-3: break
            st = -np.linalg.solve(np.eye(len(c)) + (Z.T * (w * (1 - w))) @ Z, gr); a, f0 = 1., .5 * c @ c + np.sum(np.logaddexp(0, -z)); inner += 1
            while .5 * (c + a * st) @ (c + a * st) + np.sum(np.logaddexp(0, -(z + a * (Z @ st)))) > f0 + 1e-4 * a * (gr @ st) + 1e-13 * f0 and a > 1e-8: a /= 2
            c = c + a * st
        z = Z @ c; y = V @ c; H.append(f(y, z)); r = y - C.T @ expit(-z)
        if fs is not None and H[-1] - fs <= tol * (f(0 * y, 0 * z) - fs): return t + 1, inner
    return H[-1], inner



def newton_cg(C, f, tol, fs, eta, ew, cap=3000):
    n = C.shape[1]; y = np.zeros(n); z = C @ y; f0 = f(y, z); pairs = 0; old = None
    while pairs < cap:
        w = expit(-z); g = y - C.T @ w; pairs += 1; ng = np.linalg.norm(g); D = w * (1 - w); d = 0 * y; r = -g; p = r; rr = r @ r
        et = eta if old is None or not ew else min(eta, max(.9 * (ng / old) ** 1.5, 1e-6)); old = ng
        while np.sqrt(rr) > et * ng:
            q = p + C.T @ (D * (C @ p)); pairs += 1; a = rr / (p @ q); d = d + a * p; r = r - a * q; rn = r @ r; p = r + rn / rr * p; rr = rn
        zd = C @ d; a, F = 1., f(y, z)                                   # not counted: product for the line search
        while f(y + a * d, z + a * zd) > F + 1e-4 * a * (g @ d) and a > 1e-10: a /= 2
        y = y + a * d; z = z + a * zd
        if f(y, z) - fs <= tol * (f0 - fs): return pairs
    return None


def competitors(C, f, tol, fs):
    N, n = C.shape; f0 = N * np.log(2); row = {}
    for name, m, o in (("lbfgs10", "L-BFGS-B", dict(maxcor=10)), ("lbfgs50", "L-BFGS-B", dict(maxcor=50)), ("cg", "CG", {})):
        hist = []
        def fg(y): z = C @ y; v = f(y, z); hist.append(v); return v, y - C.T @ expit(-z)
        minimize(fg, np.zeros(n), jac=True, method=m, options=dict(maxiter=20000, gtol=1e-12, **({"maxfun": 20000, "ftol": 0} if m != "CG" else {}), **o)); b = np.minimum.accumulate(hist)
        row[name] = next((i + 1 for i, v in enumerate(b) if v - fs <= tol * (f0 - fs)), None)
    nc = [newton_cg(C, f, tol, fs, e, w) for e in (.5, .1) for w in (False, True)]; row["newton_cg"] = min((v for v in nc if v), default=None)
    return row


if __name__ == '__main__':
    out = []
    for F in (1., 1e2, 1e4, 1e6):
        rows = []
        for seed in range(3):
            C, f, lam = setup(F, seed); f0 = N * np.log(2); fs, _ = subspace(C, f, 0, None, 150); row = {}; tol = 1e-8
            row["subspace"], row["inner"] = subspace(C, f, tol, fs)
            row.update(competitors(C, f, tol, fs))
            K = np.arange(60); row["bound"] = float(np.min(2 * K + .5 + (1 + np.sqrt(1 + 8 * lam[:60])) / 4 * np.log(2 / tol))); rows.append(row)
        med = {q: (float(np.median([r[q] for r in rows])) if all(r[q] is not None for r in rows) else None) for q in rows[0]}; print(dict(factor=F, **med), flush=True); out.append(dict(factor=F, **med, runs=rows))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/logistic.json"), "w"), indent=1)
