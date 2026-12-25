"""Proximal term in the subspace problem (theorem prox): number of gradients until f(w_t)-min f <= tol (f(0)-min f) for varkappa = c sqrt(P), c = 0 (exact subspace minimization), 1/4, 1/2.
Problems: (a) the logistic problems of logistic.py (P=100, ten outliers enlarged by F), (b) f(y)=|y|^2/2 + sum_i huber(<c_i,y>-e_i) with k outliers
and the other eigenvalues equal (huber) or decaying like i^-2 (decay).  Writes results/smooth/proximal_MODE.json.
usage: proximal.py logistic|huber|decay"""
import os, sys, json, numpy as np
from scipy.special import expit


def run(C, phi, n, vk, tol, fs=None, maxit=200):
    """phi(z) -> value, gradient, second derivative of the separable part; f(y)=|y|^2/2+phi(Cy)"""
    N = C.shape[0]; w = np.zeros(0); V = np.zeros((n, 0)); Z = np.zeros((N, 0)); f0 = phi(np.zeros(N))[0]; best = np.inf; g = C.T @ phi(np.zeros(N))[1]
    for t in range(maxit):
        for _ in range(2): g = g - V @ (V.T @ g)
        d = np.linalg.norm(g)
        if d < 1e-12 and fs is None: break
        if d >= 1e-12: V = np.c_[V, g / d]; Z = np.c_[Z, C @ V[:, -1]]; w = np.r_[w, 0.]
        c = w.copy(); I = np.eye(len(c))
        F = lambda c: .5 * c @ c + .5 * vk * np.sum((c - w) ** 2) + phi(Z @ c)[0]
        for _ in range(100):
            v, p, h = phi(Z @ c); G = c + vk * (c - w) + Z.T @ p
            if np.linalg.norm(G) < 1e-13 * (1 + np.linalg.norm(Z.T @ p)): break
            st = -np.linalg.solve((1 + vk) * I + (Z.T * h) @ Z, G); a = 1.; q = F(c)
            while F(c + a * st) > q + 1e-4 * a * (G @ st) and a > 1e-10: a /= 2
            if a <= 1e-10: break
            c = c + a * st
        w = c; v, p, h = phi(Z @ w); f = .5 * w @ w + v; g = V @ w + C.T @ p; best = min(best, f)
        if fs is not None and f - fs <= tol * (f0 - fs): return t + 1
    return best if fs is None else None


def logistic(F, seed, k=10, n=400, N=1500, P=100.):
    g = np.random.default_rng(seed); s2 = 4 * (P - 1) * np.r_[F * np.logspace(-1 if F > 1 else 0, 0, k)[::-1], np.linspace(1, .3, n - k)]
    C = np.linalg.qr(g.standard_normal((N, n)))[0] * np.sqrt(s2) @ np.linalg.qr(g.standard_normal((n, n)))[0].T
    s = np.sign(C @ g.standard_normal(n) / np.sqrt(np.mean(C ** 2) * n) + g.standard_normal(N)); C = C * s[:, None]
    return C, n, P, lambda z: (np.sum(np.logaddexp(0, -z)), -expit(-z), expit(-z) * expit(z))


def huber(P, k, F, seed, n=300, N=900, decay=False):
    g = np.random.default_rng(seed); s2 = (P - 1) * np.r_[np.full(k, F), np.arange(1., n - k + 1) ** (-2 if decay else 0)]; C = np.linalg.qr(g.standard_normal((N, n)))[0] * np.sqrt(s2) @ np.linalg.qr(g.standard_normal((n, n)))[0].T
    e = C @ g.standard_normal(n) / np.sqrt(P) + g.standard_normal(N); h = 10 ** g.uniform(-2, 0, N) * np.std(e)
    def phi(z): z = z - e; a = abs(z); return np.sum(np.where(a <= h, z * z / 2, h * a - h * h / 2)), np.clip(z, -h, h), (a <= h) * 1.
    return C, n, P, phi


out = []; mode = sys.argv[1]
cases = [("logistic F=%g" % F, lambda s, F=F: logistic(F, s)) for F in (1., 1e4)] if mode == "logistic" else [("%s P=%g k=%d" % (mode, P, k), lambda s, P=P, k=k: huber(P, k, 1e4, s, decay=mode == "decay")) for P in (100., 1e3, 1e4) for k in (0, 5)]
for name, make in cases:
    rows = []
    for seed in range(3):
        C, n, P, phi = make(seed); fs = run(C, phi, n, 0., 0, None, 150 if mode == "logistic" else 299); rows.append([run(C, phi, n, c * P ** .5, 1e-6, fs, 400) for c in (0., .25, .5)])
    out.append(dict(problem=name, counts=rows)); print(name, rows, flush=True)
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/smooth"); os.makedirs(R, exist_ok=True); json.dump(out, open(os.path.join(R, "proximal_%s.json" % mode), "w"), indent=1)
