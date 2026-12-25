"""Additive term 8/5 k + 3/4 (ends: check_additive_ends.py): chain argument.  u_j=E v_j, a_j=|u_j|^2, rho=max(0,-<u_s,u_t>).  Checks
(1) l(a+s)=1-sqrt(1-a-s) <= 1.1 a + s/2 for a<=5/8, 0<=s<=sqrt(a(1-a)/2) (grid);
(2) random and structured orthonormal systems: chain of indices with a<=5/8 (drops at the two ends as in the proof), roots theta_i of P theta^2+c- theta=c-+c+,
    0<=theta<=1, and sum theta_i >= (N - 1.6 (1+Theta/(2P)) k - 3/4)/Theta;
(3) runs of the method: L_t-L_s >= ((1-a_s-x) d_s^2+(1-a_t-rho^2/x) d_t^2)/(2P) for x=rho, and the final bound for the certified gap."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src"))
import spancut.core as C
g = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
a = np.linspace(0, 5 / 8, 2001)[:, None]; s = np.linspace(0, 1, 501)[None] * np.sqrt(a * (1 - a) / 2); print("(1) min of 1.1a+s/2-l: %.2e" % np.min(1.1 * a + s / 2 - 1 + np.sqrt(1 - a - s)))


def chain(U, P):
    """U: rows u_2..u_{N+2} (iterations 1..N and the end point); returns sum of theta, min and max theta"""
    N = len(U) - 1; a = np.sum(U ** 2, 1); T = [t for t in range(N) if a[t] <= 5 / 8]; rho = lambda i, j: max(0., -U[i] @ U[j])
    if len(T) > 1 and 1 - a[T[0]] - rho(T[0], T[1]) < 0: T = T[1:]
    if len(T) > 1 and 1 - a[T[0]] - rho(T[0], T[1]) < -1e-12: raise AssertionError("second drop at the start")
    def last(T): r = rho(T[-1], N); cp = 1 - a[T[-1]] - (r * r / (1 - a[N]) if r > 1e-14 else 0.); cm = 1 - a[T[-1]] - rho(T[-2], T[-1]) if len(T) > 1 else 0.; assert (1 - a[T[-1]]) * (1 - a[N]) - r * r >= -1e-13, 'Gram determinant'; return cm + max(cp, 0)
    if len(T) > 1 and last(T) < 0: T = T[:-1]
    if len(T) > 1 and last(T) < -1e-12: raise AssertionError("second drop at the end")
    th = []
    for i, t in enumerate(T):
        cm = 0. if i == 0 else 1 - a[t] - rho(T[i - 1], t)
        if i + 1 < len(T): cp = 1 - a[t] - rho(t, T[i + 1])
        else: r = rho(t, N); cp = max(0., 1 - a[t] - (r * r / (1 - a[N]) if r > 1e-14 else 0.))
        h2 = cm + cp; assert h2 >= -1e-10, h2; th.append((np.sqrt(cm * cm + 4 * P * max(h2, 0)) - cm) / (2 * P))
    return sum(th), min(th, default=0), max(th, default=0)


w = np.inf; best = 0.; lo, hi = np.inf, 0.
for T in range(4000):
    k = int(g.integers(1, 9)); N = int(g.integers(2, 60)); P = 10 ** g.uniform(0, 5); n = N + 1; mode = g.integers(5); Th = (1 + np.sqrt(1 + 8 * P)) / 4
    if mode == 0: U = np.linalg.qr(g.standard_normal((max(n, k), max(n, k))))[0][:n, :k]
    else:                                                          # runs of (anti)parallel vectors, one run per outlier, sum of squares 1 in each run
        U = np.zeros((n, k)); pos = int(g.integers(0, 3)); order = g.permutation(k)
        for e in order:
            m = int(g.integers(1, 7)); q = [np.ones(m), g.random(m), g.random(m) ** 3, 1. + (np.arange(m) == m // 2) * g.uniform(0, 3)][mode - 1]; q = q / np.linalg.norm(q) * (-1.) ** np.arange(m)
            for z in range(m):
                if pos + z < n: U[pos + z, e] = q[z]
            pos += m if g.random() < .7 else max(1, m - 1)
        Q = np.linalg.norm(U, 2); U = U / max(1, Q)                 # U U^T <= I, so U is a block of an orthonormal system
        if g.random() < .5: U = U @ np.linalg.qr(g.standard_normal((k, k)))[0]
    S, mi, ma = chain(U, P); lo, hi = min(lo, mi), max(hi, ma); bound = N - 1.6 * (1 + Th / (2 * P)) * k - .75; w = min(w, S * Th - bound); best = max(best, (N - S * Th) / k if k >= 4 else 0)
print("(2) smallest slack %.3f, theta in [%.1e, %.3f], largest loss per outlier incl. ends (k>=4) %.3f" % (w, lo, hi, best))


class Op:
    def __init__(s, A): s.A = A; s.m, s.n = A.shape; s.cnt = 0
    def G(s, x): s.cnt += 1; return s.A @ x
    def Gt(s, y): s.cnt += 1; return s.A.T @ y


class Mem(C.Memory):
    def add(s, r, *a, **k): d = super().add(r, *a, **k); s.vs.append((s.V[s.k - 1].copy(), d) if d else None); return d


W = [np.inf, np.inf]; runs = 0
for T in range(40):
    n = int(g.integers(12, 45)); s = (1 + np.arange(n)) ** (-g.choice([0, .3, 1]) / 2.); kk = int(g.integers(1, 7)); s[:kk] *= 10 ** g.uniform(.5, 3, kk); s = np.sort(s)[::-1]
    Q = np.linalg.qr(g.standard_normal((n, n)))[0]; A = Q * s @ np.linalg.qr(g.standard_normal((n, n)))[0].T; mu = 10 ** g.uniform(-4, 0); l, u = -g.random(n), g.random(n); b = A @ g.standard_normal(n) + .1 * g.standard_normal(n); mem = Mem(Op(A)); mem.vs = []
    r = C.spancut(mem.op if hasattr(mem, "op") else Op(A), b, mu, l, u, tols=(1e-9,), mem=mem, inner=1e-10, maxsteps=200); Us = np.array([h[2] for h in r.hist]); L = np.array([h[3] for h in r.hist]); V = mem.vs[1:]
    gp = np.r_[.5 * b @ b, Us[:-1]] - L; fl = 1e-10 * abs(Us[-1]); M = min(len(L), len(V), next((i for i, v in enumerate(V) if v is None), len(V)), next((i for i, q in enumerate(gp) if q <= fl), len(gp)))
    if M < 4: continue
    runs += 1; d = np.array([V[t][1] for t in range(M)]); lam = 1 + s ** 2 / mu
    for k in range(1, min(n - 1, 12)):
        X = np.array([Q[:, :k].T @ V[t][0] for t in range(M)]); a = np.sum(X ** 2, 1); P = lam[k]; Th = (1 + np.sqrt(1 + 8 * P)) / 4
        for i in range(M):
            for j in range(i + 1, M):
                R = max(0., -X[i] @ X[j]); W[0] = min(W[0], (L[j] - L[i] - ((1 - a[i] - R) * d[i] ** 2 + (1 - a[j] - R) * d[j] ** 2) / (2 * P)) / (L[j] - L[i] + 1e-10 * abs(Us[-1])))
        for N in range(1, M): S = chain(X[:N + 1], P)[0]; W[1] = min(W[1], np.log(gp[0] / gp[N]) - S)
print("(3) runs %d: pair inequality, smallest relative slack %.2e; log(g_1/g_{N+1}) - sum theta >= %.3f" % (runs, W[0], W[1]))
