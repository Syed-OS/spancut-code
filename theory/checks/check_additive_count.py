"""Count in proposition `additive` with 3/4: hill climbing over orthonormal systems (N<=9, k<=3, P in [1,1e6]) to minimize
slack = 11/15 + 8/5 K sum_{t<=N+1} alpha_t - (N - Theta sum theta_i)  (this is what the proof shows; sum alpha <= k)."""
import time, numpy as np
g = np.random.default_rng(5)
def slack(U, P):
    n, k = U.shape; N = n - 1; U = U / max(1, np.linalg.norm(U, 2) * (1 + 1e-9)); G = U @ U.T; a = np.diag(G); Th = (1 + np.sqrt(1 + 8 * P)) / 4; rm = 0
    rho = np.maximum(0, -G); T = [t for t in range(N) if a[t] <= .625]; end = lambda t: 1 - a[t] - rho[t, N] ** 2 / max(1 - a[N], 1e-12)
    if len(T) > 1 and 1 - a[T[0]] - rho[T[0], T[1]] < 0: T = T[1:]; rm += 1
    if len(T) > 1 and 1 - a[T[-1]] - rho[T[-2], T[-1]] + end(T[-1]) < 0: T = T[:-1]; rm += 1
    s = 0.
    for i, t in enumerate(T):
        cm = 1 - a[t] - rho[T[i - 1], t] if i else 0.; cp = 1 - a[t] - rho[t, T[i + 1]] if i + 1 < len(T) else end(t)
        s += (np.sqrt(cm * cm + 4 * P * max(cm + cp, 0)) - cm) / 2 / P
    return 11 / 15 + 1.6 * (1 + Th / 2 / P) * a.sum() - N + Th * s, rm
best = {0: (9,), 1: (9,), 2: (9,)}; t0 = time.time(); runs = 0
while time.time() - t0 < 30:
    n = int(g.integers(2, 11)); k = int(g.integers(1, 4)); P = 10 ** g.uniform(0, 6); U = g.normal(size=(n, k)) * g.choice([.05, .4]); runs += 1
    if g.random() < .5: U[0, 0] = .72; U[1, 0] = -.69
    if g.random() < .5 and n > 3: U[-2, -1] = .75; U[-3, -1] = -.6; U[-1, 0] = .9
    f, r = slack(U, P); h = .2
    for _ in range(400):
        V = U + h * g.normal(size=U.shape) * (g.random(U.shape) < .5); Q = min(1e6, max(1, P * np.exp(h * g.normal()))); f2, r2 = slack(V, Q)
        if f2 < best[r2][0]: best[r2] = (f2, n - 1, k, Q, np.round(np.sum((V / max(1, np.linalg.norm(V, 2))) ** 2, 1), 2))
        if f2 <= f: U, P, f, h = V, Q, f2, min(.5, 1.3 * h)
        else: h = max(1e-3, .95 * h)
print("runs", runs)
for r in best: print("removed", r, ": smallest slack %.4f at N=%s k=%s P=%.3g alpha=%s" % best[r] if len(best[r]) > 1 else "not found")
