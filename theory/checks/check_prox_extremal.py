"""Extremal function of exact subspace minimization (theorem sharp, explicit construction of extremal_function.py), k=0: errors of w_t for varkappa = c sqrt(P), c=0, 1/4, 1/2.
c=0 must reproduce the factor r per step; theorem prox predicts a faster decrease for c>0.
usage: check_prox_extremal.py P N"""
import sys, json, os, numpy as np, cvxpy as cp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extremal_function import minrho, feas
P, N = float(sys.argv[1]), int(sys.argv[2]); nmax = max(N + 2, int(8 * P ** .5)); rho, x = minrho(P, nmax); mu, g = 1 - np.exp(x[0]), np.exp(x[1]); lo, hi = feas(P, rho, mu, g, nmax); F = (lo + hi) / 2
r = 1 - rho * P ** -.5; L = P - 1; n = N + 2; z = r ** (np.arange(n) / 2); z[-1] = np.sqrt(r ** (N + 1) / (1 - r))
X = np.array([[z[j] * (mu ** (t - j) if j < t else 1) for j in range(n)] for t in range(N + 1)] + [np.zeros(n)]); G = np.zeros((N + 2, n))
for t in range(N + 1): G[t, t] = g * r ** (t / 2)
f = np.append(F * r ** np.arange(N + 1), 0.); e = G - X; h = f - (X ** 2).sum(1) / 2; Xi = X - e / L; c = h - (e ** 2).sum(1) / (2 * L); out = {}
al = cp.Variable(N + 2, nonneg=True)
def env(xx):                                                      # f and its gradient at a point: envelope of the hull of (Xi, c)
    p = cp.Problem(cp.Minimize(L / 2 * cp.sum_squares(xx - Xi.T @ al) + c @ al), [cp.sum(al) == 1]); p.solve(solver=cp.CLARABEL, tol_gap_abs=1e-13, tol_gap_rel=1e-13, tol_feas=1e-13)
    return p.value + xx @ xx / 2, xx + L * (xx - Xi.T @ al.value)
for cc in (0., .25, .5):
    vk = cc * P ** .5; w = X[0].copy(); V = np.zeros((n, 0)); val, gr = env(w); err = [val]
    for t in range(N):
        gr = gr - V @ (V.T @ gr); gr = gr - V @ (V.T @ gr); V = np.column_stack([V, gr / np.linalg.norm(gr)]); q = cp.Variable(V.shape[1]); y = X[0] + V @ q
        p = cp.Problem(cp.Minimize(cp.sum_squares(y) / 2 + vk / 2 * cp.sum_squares(y - w) + L / 2 * cp.sum_squares(y - Xi.T @ al) + c @ al), [cp.sum(al) == 1]); p.solve(solver=cp.CLARABEL, tol_gap_abs=1e-13, tol_gap_rel=1e-13, tol_feas=1e-13)
        w = X[0] + V @ q.value; val, gr = env(w); err.append(val)
    err = np.array(err) / err[0]; out[cc] = err.tolist(); i = N // 2
    print("P=%g c=%.2f: error/f(0) at t=%d,%d: %.3e %.3e ; mean factor per step %.4f (r=%.4f, triple momentum %.4f)" % (P, cc, i, N, err[i], err[N], err[N] ** (1 / N), r, (1 - P ** -.5) ** 2), flush=True)
dev = np.abs(np.array(out[0.]) / r ** np.arange(N + 1) - 1); good = int(np.argmax(dev > 5e-3)) if np.any(dev > 5e-3) else N + 1      # c=0 must reproduce r^t; later steps are not trusted
i = min(good - 1, N // 2); print("c=0 reproduces r^t within 0.5%% for t < %d; errors at t=%d:" % (good, i), {k: float("%.4g" % v[i]) for k, v in out.items()})
if good <= N // 2: sys.exit("INVALID: subspace problems not solved accurately enough, nothing saved")
json.dump(dict(P=P, r=r, valid_until=good - 1, errors=out), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/smooth/extremal_P%g.json" % P), "w"))
