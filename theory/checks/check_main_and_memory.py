"""Theorems `main` and `mem`: Algorithm 1 with (i) full memory, (ii) Ritz resets with q kept vectors every m iterations.
Checks for all k and all N: the angle bound sum(a_{t+1}+a_{t+2}) <= 2k+2 rho_k N, the gain L_{t+1}-L_t >= delta^2/(2 q_t) with q_t from the proof,
the rate log(g_1/g_{N+1}) >= ((1-2rho_k)N-2k-1/2)/Theta_k, Theta_k = (1+sqrt(1+8P_k))/4, and the spectrum-free count 3q+1+(2.6 sqrt(P_q)+1) log(1/eps)."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
import spancut.core as C
seed, tests = int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(sys.argv[2]) if len(sys.argv) > 2 else 150


class Op:
    def __init__(s, A): s.A = A; s.m, s.n = A.shape; s.cnt = 0
    def G(s, x): s.cnt += 1; return s.A @ x
    def Gt(s, y): s.cnt += 1; return s.A.T @ y


class Mem(C.Memory):
    def add(s, r, *a, **k):
        d = super().add(r, *a, **k)
        if hasattr(s, "vs"): s.vs.append((s.V[s.k - 1].copy(), d) if d else None)
        return d


g = np.random.default_rng(seed); W = dict(rate=np.inf, angle=np.inf, gain=np.inf, count=np.inf); steps = 0; tight = np.inf
for T in range(tests):
    n = int(g.integers(12, 60)); a = g.choice([0, .3, 1, 2, 3]); s = (1 + np.arange(n)) ** (-a / 2.)
    kk = int(g.integers(0, 6)); s[:kk] *= 10 ** g.uniform(0, 2.5, kk); s = np.sort(s)[::-1]
    U = np.linalg.qr(g.standard_normal((n, n)))[0]; R = np.linalg.qr(g.standard_normal((n, n)))[0] if g.random() < .7 else np.eye(n)
    A = U * s @ R.T; mu = 10 ** g.uniform(-4, 0); w = 10 ** g.uniform(-2, 1)
    l, u = -w * g.random(n), w * g.random(n); b = A @ (g.standard_normal(n) * w) + .1 * w * g.standard_normal(n) * s.max() ** g.random()
    q = int(g.choice([0, 1, 2, 3, 5, 8])); m = int(g.choice([1, 1, 2, 5])); full = g.random() < .3
    op = Op(A); mem = Mem(op); mem.vs = []
    r = C.spancut(op, b, mu, l, u, tols=(1e-9,), window=0 if full else m, thick=0 if full else q, mem=mem, inner=1e-9, maxsteps=400)
    F0 = r.r0 if hasattr(r, "r0") else None
    Us = np.array([h[2] for h in r.hist]); Ls = np.array([h[3] for h in r.hist]); N = len(Ls)
    if N < 3: continue
    V = [v for v in mem.vs]; V = V[len(V) - (N if V[-1] is None or len(V) >= N else len(V)):]  # directions v_{t+1}, t=1.. (first entry is S_1)
    V = [v for v in mem.vs][1:]
    x0 = np.clip(np.zeros(n), l, u); U1 = .5 * np.sum((A @ x0 - b) ** 2) + .5 * mu * x0 @ x0
    gp = np.r_[U1, Us[:-1]] - Ls                                   # g_t, t=1..N
    lam = 1 + s ** 2 / mu; fl = 1e-11 * abs(Us[-1]); Ai = (U / lam) @ U.T
    ok = np.arange(N) if gp.min() > fl else np.arange(np.argmax(gp <= fl))
    if len(ok) < 3: continue
    ks = range(0, n) if full else range(0, min(q, n - 1) + 1)
    ang = np.array([[np.sum((U[:, :k].T @ v[0]) ** 2) if v is not None else 0 for v in V] for k in ks])
    for i, k in enumerate(ks):
        rho = 0 if full or k == 0 else (s[q] / s[k - 1]) ** 2 if q < n else 0
        P = lam[k]; t = ok[1:]                                      # gap index t+1 after t iterations
        W["rate"] = min(W["rate"], np.min(np.log(gp[0] / gp[t]) - ((1 - 2 * rho) * t - 2 * k - .5) / ((1 + np.sqrt(1 + 8 * P)) / 4)))
        c = np.cumsum(ang[i]); M = min(len(c) - 1, N - 1)
        if M > 0: W["angle"] = min(W["angle"], np.min(2 * k + 2 * rho * np.arange(1, M + 1) - c[:M] - (c[1:M + 1] - c[0])) + 1e-9)
    if not full and q < n:
        W["count"] = min(W["count"], np.min(3 * q + 1 + (2.6 * np.sqrt(lam[q]) + 1) * np.log(gp[0] / gp[ok[1:]]) - (ok[1:] - 1)))
    for t in range(min(len(ok) - 2, len(V) - 1)):
        if V[t] is None or V[t + 1] is None: continue
        v, d = V[t]; vv = V[t + 1][0]; iq = v @ Ai @ v - (v @ Ai @ vv) ** 2 / (vv @ Ai @ vv); gain = Ls[t + 1] - Ls[t]
        if gain > 1e-8 * abs(Us[-1]) and d > 1e-6: W["gain"] = min(W["gain"], gain / (d ** 2 / 2 * iq) - 1)
    steps += N
print("seed", seed, "tests", tests, "iterations", steps, "| min slack (>=0 passes, gain up to rounding):", {k: float("%.3g" % v) for k, v in W.items()})
