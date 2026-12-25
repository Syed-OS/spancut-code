"""Proposition `additive`: the recursion itself. Random orthonormal systems (short chains, a_t in (1/2,5/8], antiparallel neighbours), random delta (delta_{N+1}=0 in a third),
the smallest L_t that all pair gains allow, gamma updated with equality (theta=0 off the chain). Checks h_i >= 0 after at most one removal per end, theta in [0,1],
gamma_{N+1} <= prod(1-theta_i) gamma_1 and Theta sum theta_i >= N-11/15-8/5(1+Theta/(2P)) sum alpha_t. Counts how often each case occurs."""
import time, numpy as np
g = np.random.default_rng(11); cnt = dict(cases=0, rem_first=0, rem_last=0, both=0, neg_cm=0, M1=0, M2=0, M3=0); sl = [np.inf] * 5; sl2 = [np.inf] * 3; t0 = time.time()
def step(N, k, P, mode):
    n = N + 1
    if mode == 0: U = np.linalg.qr(g.normal(size=(max(n, k),) * 2))[0][:n, :k]
    else:
        U = g.normal(size=(n, k)) * .1; i = 0
        while i < n:
            m = int(g.integers(2, 5)); e = g.normal(size=k); e /= np.linalg.norm(e); q = np.sqrt(g.uniform(.3, .66, m)) * (-1.) ** np.arange(m); q = q / max(1, np.linalg.norm(q))
            for z in range(min(m, n - i)): U[i + z] = q[z] * e + .02 * g.normal(size=k)
            i += m + int(g.integers(0, 2))
        U /= max(1, np.linalg.norm(U, 2)) * (1 + 1e-12)
    if mode == 1 and g.random() < .3:                          # first and last pair with a drop at both ends (three outliers in orthogonal directions)
        while True:
            W = np.linalg.qr(g.normal(size=(3, 2)))[0]; H = W @ W.T; q = np.diag(H)
            if .5 < q[1] <= .625 and q[0] <= .625 and q[2] < 1 - 1e-6 and 2 * (1 - q[1]) - max(0, -H[0, 1]) - max(0, -H[1, 2]) ** 2 / (1 - q[2]) < 0: break
        x = g.uniform(.51, .62); N = 4 + int(g.integers(0, 4)); n = N + 1; k = 3; U = np.zeros((n, 3)); U[0, 0], U[1, 0] = x ** .5, -(1 - x) ** .5; U[n - 3:, 1:] = W
    G = U @ U.T; a = np.diag(G).copy(); rho = np.maximum(0, -G); np.fill_diagonal(rho, 0)
    de = 10 ** g.uniform(-2, 2, n); de[N] *= g.random() > .33; L = np.zeros(n)
    for t in range(1, n):
        L[t] = max(L[s] + max(0, (1 - a[s]) * de[s] ** 2 + (1 - a[t]) * de[t] ** 2 + 2 * G[s, t] * de[s] * de[t]) / 2 / P for s in range(t))
    T = [t for t in range(N) if a[t] <= .625]; Th = (1 + np.sqrt(1 + 8 * P)) / 4; r1 = r2 = 0
    end = lambda t: 1 - a[t] - (rho[t, N] ** 2 / (1 - a[N]) if rho[t, N] > 1e-13 else 0)
    if len(T) > 1 and 1 - a[T[0]] - rho[T[0], T[1]] < 0: T = T[1:]; r1 = 1
    if len(T) > 1 and 1 - a[T[-1]] - rho[T[-2], T[-1]] + end(T[-1]) < 0: T = T[:-1]; r2 = 1
    M = len(T); cnt["cases"] += 1; cnt["rem_first"] += r1; cnt["rem_last"] += r2; cnt["both"] += r1 * r2
    if M in (1, 2, 3): cnt["M%d" % M] += 1
    if not M: return
    cm = [0.] + [1 - a[T[i]] - rho[T[i - 1], T[i]] for i in range(1, M)]; cp = [1 - a[T[i]] - rho[T[i], T[i + 1]] for i in range(M - 1)] + [end(T[-1])]
    cm, cp = np.array(cm), np.array(cp); h = cm + cp; cnt["neg_cm"] += np.any(cm < 0); sl[0] = min(sl[0], h.min() * (1 - a[N])); sl[4] = min(sl[4], h.min() if 1 - a[N] > 1e-6 else np.inf); h = np.maximum(h, 0)
    th = (np.sqrt(cm ** 2 + 4 * P * h) - cm) / 2 / P; sl[1] = min(sl[1], th.min(), 1 - th.max())
    g1 = 10 ** g.uniform(-3, 4) * de.max() ** 2 / P; ga = g1; scale = g1; d = dict(zip(T, th))
    for t in range(N): x = d.get(t, 0.); ga = (1 - x) * ga + .5 * x * x * de[t] ** 2 - (L[t + 1] - L[t]); scale = max(scale, .5 * de[t] ** 2)
    sl[2] = min(sl[2], (np.prod(1 - th) * g1 - ga) / scale); sl[3] = min(sl[3], Th * th.sum() - (N - 11 / 15 - 1.6 * (1 + Th / 2 / P) * a.sum())); sl2[r1 + r2] = min(sl2[r1 + r2], Th * th.sum() - (N - 11 / 15 - 1.6 * (1 + Th / 2 / P) * a.sum()))
while time.time() - t0 < 25: step(int(g.integers(1, 14)), int(g.integers(1, 7)), 10 ** g.uniform(0, 4), int(g.random() < .85))
print(cnt); print("smallest slack: h*(1-a_{N+2}) %.1e, theta %.1e, recursion (relative) %.1e, count %.3f, h where a_{N+2} < 1-1e-6: %.1e" % tuple(sl))
print("smallest count slack with 0, 1, 2 removals:", *("%.3f" % x for x in sl2))
