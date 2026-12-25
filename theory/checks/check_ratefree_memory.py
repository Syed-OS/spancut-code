"""Independent test of the bounds without the first gap for limited memory (Theorem mem): for k <= q with 2 rho_k < 1 and (1-2 rho_k) N >= 2k+5/2
g_{N+1} <= 2(k+1)/(1-2 rho_k) P_k (D*-L_1) exp(-((1-2 rho_k)N-2k-5/2)/Theta_k), and g_{N+1} <= eps F* for N >= 3q+4+(2.6 sqrt(P_q)+1) log(18(q+1)P_q/eps).
Random problems with r = mu/2|x|^2 + bounds, outliers, resets at random iterations.  Prints instances, largest quotient, violations."""
import numpy as np
rng = np.random.default_rng(11)


def model(V, W, b, mu, l, u, c):                                     # max of D over the span of V, W = G'V
    Vb = V.T @ b

    def f(c):
        x = np.clip(-(W @ c) / mu, l, u); return -.5 * c @ c - c @ Vb + (W @ c) @ x + .5 * mu * x @ x, x
    v, x = f(c)
    for _ in range(300):
        g = -c - Vb + W.T @ x
        if np.linalg.norm(g) < 1e-13 * (1 + np.linalg.norm(Vb)):
            break
        fr = (x > l) & (x < u); d = np.linalg.solve(np.eye(len(c)) + W[fr].T @ W[fr] / mu, g); s = 1.
        while True:
            v2, x2 = f(c + s * d)
            if v2 >= v + 1e-4 * s * (g @ d) or s < 1e-12:
                break
            s /= 2
        c = c + s * d; v, x = v2, x2
    return c, v, x


worst = worst_eps = 0; cnt = viol = resets = 0
for inst in range(400):
    m, n = rng.integers(40, 120), rng.integers(60, 200); mu = 10**rng.uniform(-2.5, -.5); q = rng.integers(0, 5); p = rng.uniform(.1, 1)
    r = min(m, n); U = np.linalg.qr(rng.normal(size=(m, m)))[0][:, :r]; Z = np.linalg.qr(rng.normal(size=(n, n)))[0][:, :r]
    s = rng.uniform(rng.uniform(0, .9), 1, r)**rng.integers(1, 4); o = rng.integers(0, q + 1); s[:o] = 10**rng.uniform(0, 4, o); s = np.sort(s)[::-1]
    G = (U * s) @ Z.T; b = rng.normal(size=m) * 10**rng.uniform(-1, 2); u = rng.uniform(.05, 2) * np.ones(n); l = -u * rng.integers(0, 2)
    F = lambda x: .5 * np.sum((G @ x - b)**2) + .5 * mu * x @ x      # noqa: E731
    xh = np.clip(rng.normal(size=n) * rng.integers(0, 2) * 3, l, u); V = (G @ xh - b)[:, None]; V = V / np.linalg.norm(V); L, g = [], []
    for t in range(400):
        c, val, x = model(V, G.T @ V, b, mu, l, u, V.T @ y if t else np.zeros(1)); L.append(val); g.append(F(xh) - val)   # noqa: F821
        if g[-1] < 1e-10 * F(xh):
            break
        y = V @ c; d = x - xh; w = np.sum((G @ d)**2) + mu * d @ d
        if w > 0:
            xh = xh + np.clip(-((G @ xh - b) @ (G @ d) + mu * xh @ d) / w, 0, 1) * d
        w = G @ x - b - y; w -= V @ (V.T @ w); w -= V @ (V.T @ w); nw = np.linalg.norm(w)
        if nw < 1e-10 * (1 + np.linalg.norm(b)):
            break
        V = np.c_[V, w / nw]
        if rng.random() < p:
            T = G.T @ V; ew, ev = np.linalg.eigh(T.T @ T); K = V @ ev[:, ::-1][:, :q]; B = np.c_[K, y, w / nw, G @ xh - b]; B = B / np.maximum(np.linalg.norm(B, axis=0), 1e-300)
            uu, ss, _ = np.linalg.svd(B, full_matrices=False); resets += uu.shape[1] < V.shape[1]; V = uu[:, ss > 1e-11] if V.shape[1] > (ss > 1e-11).sum() else V
    if g[-1] > 1e-7 * F(xh):
        continue
    Fs = F(xh); cnt += 1; se = np.r_[s, np.zeros(60)]
    for N in range(1, len(g)):
        if g[N] < 1e-7 * Fs:
            break
        for k in range(q + 1):
            if k and se[k - 1] == 0:
                continue
            w = 1 - 2 * (se[q]**2 / se[k - 1]**2 if k else 0)
            if w <= 0 or w * N < 2 * k + 2.5:
                continue
            P = 1 + se[k]**2 / mu; B = 2 * (k + 1) / w * P * (Fs - L[0]) * np.exp(-(w * N - 2 * k - 2.5) / (.25 * (1 + np.sqrt(1 + 8 * P))))
            worst = max(worst, g[N] / B); viol += g[N] > B * (1 + 1e-6)
        Pq = 1 + se[q]**2 / mu; e = 18 * (q + 1) * Pq * np.exp(-(N - 3 * q - 4) / (2.6 * np.sqrt(Pq) + 1))
        if e <= 1:
            worst_eps = max(worst_eps, g[N] / Fs / e); viol += g[N] > e * Fs * (1 + 1e-6)
print("instances", cnt, "resets", resets, "largest gap / bound", worst, worst_eps, "violations", viol)
