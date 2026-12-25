"""mu = 0 without a logarithm.  dom r in a ball of radius R around 0.  Alternating method (plain products only):
odd iterations : exact model with nu = 0;  even iterations: model of F + nu/2|x|^2, nu = nu_t the root of G_t(nu) = nu R^2/(2a).
Every iteration stores v and f = G G^* v (rho = <v, G G^* v>).  Claims checked at every iteration and for every k:
  number of steps with rho > sigma_{k+1}^2 <= k;   certified gap <= C_a sigma_{k+1}^2 R^2 / (N/2-1-k)^2, C_a = (1+a)/(2 c_a^2);   U >= F^* >= L."""
import sys, time
import numpy as np
from common import *
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0); LIM = float(sys.argv[2]) if len(sys.argv) > 2 else 60
a = 1 / 3; ca = np.sqrt(a * (1 - a) / (1 + 3 * a)) / (2 * (1 + a)); Ca = (1 + a) / (2 * ca ** 2)
EPS0 = 1e-9                                             # nu = 0 is replaced by a tiny nu in the smooth model solver


def solve(G, b, l, u, lin, V, nu, y0):
    r = BoxR(nu, l, u, lin); c, x, L = model(r, G.T @ V, V.T @ b, V.T @ y0); return V @ c, x, L


BIG = len(sys.argv) > 3                                # third argument: larger, slowly decaying problems (longer runs)


def instance():
    m, n = (90, 90) if BIG else rng.integers(8, 26, 2); k = min(m, n); j = np.arange(1, k + 1.)
    s2 = [np.exp(-rng.uniform(.1, 2) * j), j ** -rng.uniform(.5, 4), np.r_[10 ** rng.uniform(1, 4, 3), np.ones(k - 3)], np.exp(-.1 * j ** 2), np.ones(k)][rng.choice([1, 2, 4]) if BIG else rng.integers(5)]
    s2 = np.sort(s2)[::-1]; U, W = (np.linalg.qr(rng.standard_normal((q, q)))[0] for q in (m, n)); G = (U[:, :k] * np.sqrt(s2)) @ W[:, :k].T
    w = 10 ** rng.uniform(-1, 1, n) if rng.random() < .5 else np.ones(n); lin = rng.standard_normal(n) * 10 ** rng.uniform(-4, 0) * rng.integers(0, 2)
    return G, G @ (rng.standard_normal(n) * w * rng.uniform(.2, 3)) + rng.standard_normal(m) * 10 ** rng.uniform(-4, 1), -w, w, lin, s2


def go(N=30):
    G, b, l, u, lin, s2 = instance(); m, n = G.shape; R2 = np.sum(u ** 2); s2 = np.r_[s2, np.zeros(99)]
    F = lambda x: .5 * np.sum((G @ x - b) ** 2) + lin @ x; xh = np.clip(rng.standard_normal(n) * u, l, u); V = basis([G @ xh - b], m); y = np.zeros(m)
    gap = lambda x, nu, V, y: F(x) + nu / 2 * x @ x - solve(G, b, l, u, lin, V, nu, y)[2]
    def root(x, V, y, hi):
        lo = EPS0 * s2[0]; h = lambda nu: gap(x, nu, V, y) - nu * R2 / (2 * a)
        if h(lo) <= 0: return lo
        while h(hi) > 0: hi *= 4
        for _ in range(34): mid = np.sqrt(lo * hi); lo, hi = (mid, hi) if h(mid) > 0 else (lo, mid)
        return lo
    nu = root(xh, V, y, s2[0]); rho = []; worst = -9; cnt = -9; scale = abs(F(xh)) + .5 * b @ b
    for t in range(1, N + 1):
        cur = EPS0 * s2[0] if t % 2 else nu; y, x, L = solve(G, b, l, u, lin, V, cur, y); rr = basis([1.0 * (G @ x - b)], m)
        v, d = orth(V, G @ x - b)
        if d < 1e-9 * np.sqrt(scale): break
        rN = BoxR(0 if t % 2 else nu, l, u, lin); w = x - xh; Gw = G @ w; den = Gw @ Gw + rN.mu * w @ w
        e = np.clip(-((G @ xh - b) @ Gw + lin @ w + rN.mu * xh @ w) / den, 0, 1); xn = xh + e * w
        rho.append(np.sum((G.T @ v) ** 2)); V = basis(list(V.T) + [v, G @ (G.T @ v) / rho[-1] ** .5 / s2[0] ** .5], m, 1e-12)
        if t % 2: c1, c2 = root(xn, V, y, nu), root(xh, V, y, nu); xh, nu = (xn, c1) if c1 < c2 else (xh, c2)
        else: xh = xn; nu = root(xh, V, y, nu)
        g0 = F(xh) - solve(G, b, l, u, lin, V, EPS0 * s2[0], y)[2]
        if g0 < 1e-10 * scale: break
        rs = np.sort(rho)[::-1]; cnt = max(cnt, np.max((rs - s2[:len(rs)]) / s2[0]))
        for k in range(0, t // 2 - 1): worst = max(worst, g0 / (Ca * s2[k] * R2 / (t / 2 - 1 - k) ** 2 + 1e-9 * scale))
    return worst, cnt, len(rho)


if __name__ == "__main__":
    T0 = time.time(); R = []
    while time.time() - T0 < LIM: R.append(go())
    R = np.array(R); print("runs %d  iterations %d  max gap/bound %.4f  max (rho_(j)-sigma_j^2)/sigma_1^2 %.1e   constant C_a = %.1f" % (len(R), R[:, 2].sum(), R[:, 0].max(), R[:, 1].max(), Ca))
