"""Additive term with skipping: a_j = |E_k v_j|^2.  For full memory, all k and N:
log(g_1/g_{N+1}) >= ( N - 1/2 - sum_{j=2}^{N+1} min(1, 2 a_j) - a_{N+2} ) / Theta_k   (2k is replaced by at most sum min(1,2a_j) + a_{N+2} <= 2k),
from L_t - L_s >= (1-a_{s+1}-a_{t+1}) (delta_s^2+delta_t^2)/(2 P_k) for all s < t.  Prints smallest slacks and the largest value of the additive term divided by k."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
import spancut.core as C
g = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)


class Op:
    def __init__(s, A): s.A = A; s.m, s.n = A.shape; s.cnt = 0
    def G(s, x): s.cnt += 1; return s.A @ x
    def Gt(s, y): s.cnt += 1; return s.A.T @ y


class Mem(C.Memory):
    def add(s, r, *a, **k):
        d = super().add(r, *a, **k); s.vs.append((s.V[s.k - 1].copy(), d) if d else None); return d


W = [np.inf, np.inf]; add = []; runs = 0
for T in range(int(sys.argv[2]) if len(sys.argv) > 2 else 150):
    n = int(g.integers(12, 50)); s = (1 + np.arange(n)) ** (-g.choice([0, .3, 1, 2]) / 2.); kk = int(g.integers(1, 7)); s[:kk] *= 10 ** g.uniform(.5, 3, kk); s = np.sort(s)[::-1]
    U = np.linalg.qr(g.standard_normal((n, n)))[0]; A = U * s @ np.linalg.qr(g.standard_normal((n, n)))[0].T; mu = 10 ** g.uniform(-4, 0); w = 10 ** g.uniform(-2, 1)
    l, u = -w * g.random(n), w * g.random(n); b = A @ (g.standard_normal(n) * w) + .1 * w * g.standard_normal(n); op = Op(A); mem = Mem(op); mem.vs = []
    r = C.spancut(op, b, mu, l, u, tols=(1e-9,), mem=mem, inner=1e-10, maxsteps=200); Us = np.array([h[2] for h in r.hist]); L = np.array([h[3] for h in r.hist]); V = mem.vs[1:]
    x0 = np.clip(np.zeros(n), l, u); gp = np.r_[.5 * np.sum((A @ x0 - b) ** 2) + .5 * mu * x0 @ x0, Us[:-1]] - L; fl = 1e-10 * abs(Us[-1])
    M = min(len(L), len(V), next((i for i, v in enumerate(V) if v is None), len(V)), next((i for i, q in enumerate(gp) if q <= fl), len(gp)))
    if M < 3: continue
    runs += 1; lam = 1 + s ** 2 / mu; d = np.array([V[t][1] for t in range(M)])                       # V[t] = v_{t+2} in the count of the paper (t=0 is iteration 1)
    for k in range(0, n - 1):
        a = np.array([np.sum((U[:, :k].T @ V[t][0]) ** 2) for t in range(M)]); Th = (1 + np.sqrt(1 + 8 * lam[k])) / 4
        for N in range(1, M):
            c = np.sum(np.minimum(1, 2 * a[:N])) + a[N]; W[0] = min(W[0], np.log(gp[0] / gp[N]) - (N - .5 - c) / Th)
            if 1 <= k <= kk and N == M - 1: add.append(c / k)
        for i in range(M):
            for j in range(i + 1, M):
                q = L[j] - L[i] - max(0, 1 - a[i] - a[j]) * (d[i] ** 2 + d[j] ** 2) / (2 * lam[k]); W[1] = min(W[1], q / (abs(Us[-1]) * 1e-10 + L[j] - L[i]))
print("runs", runs, "smallest slack: rate %.3f, two gradients (relative) %.2e; additive term / k: median %.2f, max %.2f" % (W[0], W[1], np.median(add), np.max(add)))
