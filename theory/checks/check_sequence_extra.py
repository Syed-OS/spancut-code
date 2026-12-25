"""Independent test of two extensions with exact model steps.
(1) Corollary seq with additional directions: sum_i max(0, N_i' - 3/2) <= 2k + sum_i Theta_k^i log(g_1^i/eps_i)_+, N_i' = regular iterations among the first N_i - 1 of problem i.
(2) Remark memrem (d) with j further dimensions in S_1: log(g_1/g_{N+1}) >= (N' - 2 rho_k (M+j) - 2k - 1/2)/Theta_k, resets in regular iterations only.
Random problems with r = mu/2|x|^2 + bounds and outliers; in the other iterations random vectors, or images of random vectors, are added.  usage: sequence_extra.py SEED"""
import sys
import numpy as np
seed = int(sys.argv[1]) if sys.argv[1:] else 1
rng = np.random.default_rng(seed)


def model(V, W, b, mu, l, u, c):                                     # max of D over the span of V, W = G'V
    Vb = V.T @ b

    def f(c):
        x = np.clip(-(W @ c) / mu, l, u)
        return -.5 * c @ c - c @ Vb + (W @ c) @ x + .5 * mu * x @ x, x
    v, x = f(c)
    for _ in range(300):
        g = -c - Vb + W.T @ x
        if np.linalg.norm(g) < 1e-13 * (1 + np.linalg.norm(Vb)):
            break
        fr = (x > l) & (x < u)
        d, s = np.linalg.solve(np.eye(len(c)) + W[fr].T @ W[fr] / mu, g), 1.
        while True:
            v2, x2 = f(c + s * d)
            if v2 >= v + 1e-4 * s * (g @ d) or s < 1e-12:
                break
            s /= 2
        c, v, x = c + s * d, v2, x2
    return c, v, x


def new(V, w):
    n0 = np.linalg.norm(w)
    for _ in range(3):
        w = w - V @ (V.T @ w)
    n = np.linalg.norm(w)
    return np.c_[V, w / n] if n > 1e-10 * n0 and n > 0 else V


def problem():
    m, n = rng.integers(40, 100), rng.integers(50, 150)
    r = min(m, n)
    U, Z = (np.linalg.qr(rng.normal(size=(a, a)))[0][:, :r] for a in (m, n))
    s = rng.uniform(rng.uniform(0, .9), 1, r)**rng.integers(1, 4)
    o = rng.integers(0, 5)
    s[:o] = 10**rng.uniform(0, 3.5, o)
    s = np.sort(s)[::-1]
    return (U * s) @ Z.T, np.r_[s, np.zeros(60)], m, n


theta = lambda s, k, mu: .25 * (1 + np.sqrt(9 + 8 * s[k]**2 / mu))     # noqa: E731


def step(G, b, mu, xh, x):
    d = x - xh
    w = np.sum((G @ d)**2) + mu * d @ d
    return xh + np.clip(-((G @ xh - b) @ (G @ d) + mu * xh @ d) / w, 0, 1) * d if w > 0 else xh


w1 = w2 = viol = n1 = n2 = 0
for inst in range(60):
    G, s, m, n = problem()
    V, reg, bound = np.zeros((m, 0)), 0., []
    for i in range(4):
        mu, b, u = 10**rng.uniform(-2.5, -.5), rng.normal(size=m) * 10**rng.uniform(-1, 2), rng.uniform(.05, 2) * np.ones(n)
        l = -u * rng.integers(0, 2)
        F = lambda x: .5 * np.sum((G @ x - b)**2) + .5 * mu * x @ x  # noqa: E731
        xh = np.clip(rng.normal(size=n) * rng.integers(0, 2) * 3, l, u)
        V, mode, Nr, y = new(V, G @ xh - b), rng.integers(0, 3), 0, None
        for t in range(1, 500):
            regular = (t % 2 == 1) if mode == 0 else rng.random() < (.6, .3)[mode - 1]
            c, val, x = model(V, G.T @ V, b, mu, l, u, V.T @ y if y is not None else np.zeros(V.shape[1]))
            y = V @ c
            if t == 1:
                g1 = F(xh) - val
                eps = max(10**rng.uniform(-7, -1) * g1, 1e-9 * F(xh))
            if regular:
                xh = step(G, b, mu, xh, x)
            if F(xh) - val <= eps:
                break                                                # stops in iteration t; Nr = regular ones among the first t - 1
            V = new(V, G @ x - b - y) if regular else new(V, rng.normal(size=m) if rng.random() < .5 else G @ rng.normal(size=n))
            Nr += regular
        reg += max(0, Nr - 1.5)
        bound.append((mu, max(0., np.log(g1 / eps))))
    n1 += 1
    B = min(2 * k + sum(theta(s, k, mu) * lg for mu, lg in bound) for k in range(12))
    w1, viol = max(w1, reg / B), viol + (reg > B + 1e-6)
for inst in range(120):
    G, s, m, n = problem()
    q, j, mu = rng.integers(0, 6), rng.integers(0, 4), 10**rng.uniform(-2.5, -.5)
    b, u = rng.normal(size=m) * 10**rng.uniform(-1, 2), rng.uniform(.05, 2) * np.ones(n)
    l = -u * rng.integers(0, 2)
    F = lambda x: .5 * np.sum((G @ x - b)**2) + .5 * mu * x @ x      # noqa: E731
    xh = np.clip(rng.normal(size=n) * rng.integers(0, 2) * 3, l, u)
    V, y, M, Nr, mode, p, n2 = new(np.zeros((m, 0)), G @ xh - b), None, 0, 0, rng.integers(0, 3), rng.uniform(.1, 1), n2 + 1
    for _ in range(j):
        V = new(V, G @ rng.normal(size=n))
    for t in range(1, 500):
        c, val, x = model(V, G.T @ V, b, mu, l, u, V.T @ y if y is not None else np.zeros(V.shape[1]))
        g = F(xh) - val
        if t == 1:
            g1 = g
        elif g > 1e-9 * F(xh):
            for k in range(q + 1):
                if k and s[k - 1] == 0:
                    continue
                rho = s[q]**2 / s[k - 1]**2 if k else 0
                a = Nr - 2 * rho * (M + j) - 2 * k - .5
                if a > 0:
                    w2, viol = max(w2, a / theta(s, k, mu) / np.log(g1 / g)), viol + (a / theta(s, k, mu) > np.log(g1 / g) + 1e-6)
        if g <= 1e-9 * F(xh):
            break
        y = V @ c
        if (t % 2 == 1) if mode == 0 else rng.random() < (.6, .3)[mode - 1]:
            xh, V, Nr = step(G, b, mu, xh, x), new(V, G @ x - b - y), Nr + 1
            if rng.random() < p:
                T = G.T @ V
                K = V @ np.linalg.eigh(T.T @ T)[1][:, ::-1][:, :q]
                K = np.linalg.qr(K)[0] if q else np.zeros((m, 0))
                for w in (y, V[:, -1], G @ xh - b):
                    K = new(K, w)
                V = K if K.shape[1] < V.shape[1] else V
        else:
            V = new(V, G @ rng.normal(size=n))
        M += 1
print('seed %d: sequences %d, largest quotient %.3f; limited memory %d, largest quotient %.3f; violations %d' % (seed, n1, w1, n2, w2, viol))
