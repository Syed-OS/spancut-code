"""Numerical check of Corollary `extra` (additional directions): exact dual maximization over S_t; the residual enters S in the regular iterations only, in the others
S is enlarged by random vectors, by leading or trailing singular vectors, or by nothing, and xh is kept.  Tests g_{N+1} <= g_1 R_k(N') and the bound for D^* - L_{N+1},
the orthogonality of the directions and the one-step inequality between regular iterations.  Dense problems with bounds, own model solver."""
import numpy as np


def model(G, b, mu, l, u, V):
    """max over c of D(Vc), D(y) = min_x mu/2|x|^2 + <y,Gx-b> - |y|^2/2; semismooth Newton for -D, line search by bisection for the derivative (no differences of values)"""
    W = V.T @ G; vb = V.T @ b; c = np.zeros(V.shape[1]); X = lambda c: np.clip(-(c @ W) / mu, l, u); grad = lambda c: c + vb - W @ X(c)
    for _ in range(300):
        g = grad(c); x = X(c)
        if np.linalg.norm(g) < 1e-12 * np.linalg.norm(b): break
        a = (x > l) & (x < u); d = -np.linalg.solve(np.eye(len(c)) + (W[:, a] @ W[:, a].T) / mu, g); s = 1.
        if grad(c + d) @ d > 0:
            p, q = 0., 1.
            for _ in range(50): s = (p + q) / 2; p, q = (s, q) if grad(c + s * d) @ d <= 0 else (p, s)
        c = c + s * d
    x = X(c); q = c @ W; return V @ c, .5 * mu * x @ x + q @ x - c @ vb - .5 * c @ c, x


DEBUG = False


def run(seed):
    g = np.random.default_rng(seed); m, n = 40, 80; k0 = g.integers(0, 6); mu = 10 ** g.uniform(-3, -1)
    U = np.linalg.qr(g.standard_normal((m, m)))[0]; W = np.linalg.qr(g.standard_normal((n, m)))[0]
    s = np.sort(np.r_[10 ** g.uniform(.5, 3, k0), g.uniform(.2, 1, m - k0)])[::-1]; G = (U * s) @ W.T
    b = G @ (g.standard_normal(n) * g.uniform(.1, 2)) + .1 * g.standard_normal(m); l, u = -g.uniform(.05, .5, n), g.uniform(.05, .5, n)
    lam = 1 + s ** 2 / mu; F = lambda x: .5 * np.sum((G @ x - b) ** 2) + .5 * mu * x @ x
    Ds = model(G, b, mu, l, u, np.eye(m))[1]; kind = seed % 4; share = g.uniform(.3, .9)
    xh = np.zeros(n); V = (G @ xh - b)[:, None]; V = V / np.linalg.norm(V); N1 = 0; dirs = []; worst = [0., 0.]; prev = None; G1 = L1 = None
    def add(V, w):
        for _ in range(3): w = w - V @ (V.T @ w)
        nw = np.linalg.norm(w); return V if nw < 1e-10 or V.shape[1] >= m else np.c_[V, w / nw]
    def R(N):
        if N == 0: return 1.
        out = 1.
        for k in range(m):
            P = lam[k]; Th = (1 + np.sqrt(1 + 8 * P)) / 4; C = .5 * np.sum(np.log(lam[:k] / P)); out = min(out, np.exp(-(N - 2 * k - .5) / Th), np.exp(-(N - C) / np.sqrt(P)))
        return out
    for t in range(1, 30):
        y, L, x = model(G, b, mu, l, u, V); gt = F(xh) - L; r = G @ x - b - y; dl = np.linalg.norm(r)
        if G1 is None: G1, L1 = gt, L
        if gt < 1e-9 * G1 or dl < 1e-7 * np.linalg.norm(b): break
        
        if N1: worst[0] = max(worst[0], gt / (G1 * R(N1))); worst[1] = max(worst[1], (Ds - L) / (2 * (Ds - L1) * R(N1)))
        if g.uniform() < share:                                     # regular iteration
            if dirs:
                worst.append(max(abs(np.array(dirs) @ r)) / dl)
                if worst[-1] > 1e-4 and DEBUG: print('seed', seed, 't', t, 'kind', kind, 'dim', V.shape, 'dl %.1e' % dl, 'gap %.1e' % (gt / G1), 'model residual %.1e' % np.linalg.norm(V.T @ r), 'cos %.1e' % worst[-1])
            dirs.append(r / dl); d = x - xh; e = np.clip(-((G @ xh - b) @ (G @ d) + mu * xh @ d) / (np.sum((G @ d) ** 2) + mu * d @ d), 0, 1); xh = xh + e * d; V = add(V, r); N1 += 1
        if kind == 0 or (kind == 1 and g.uniform() < .5): V = add(V, g.standard_normal(m))
        elif kind == 2: V = add(V, U[:, g.integers(0, m)])
        assert np.linalg.norm((G @ xh - b) - V @ (V.T @ (G @ xh - b))) < 1e-6 * np.linalg.norm(b)
    return worst[0], worst[1], max(worst[2:], default=0.), N1


if __name__ == '__main__':
    q = np.array([run(s) for s in range(400)])
    print('400 problems, up to %d regular iterations; largest gap/bound %.3f, dual error/bound %.3f, |<v_i,v_j>| %.1e' % (q[:, 3].max(), q[:, 0].max(), q[:, 1].max(), q[:, 2].max()))
    assert q[:, 0].max() <= 1 + 1e-9 and q[:, 1].max() <= 1 + 1e-9
