"""Transfer of the proof of Park, Park and Ryu (Theorem 3, arXiv:2102.07366) to exact minimization over the span of all gradients.
Independent test: f(y) = |y|^2/2 + sum_i w_i phi(<a_i,y>-c_i), I <= Hess f <= P; the Lyapunov function
V_k = f(x_k)-f* - |g_k|^2/(2P) + |z_{k+1}-x*|^2/2 has to satisfy (1+gamma) V_{k+1} <= V_k."""
import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(5); worst = -np.inf; cnt = 0
for trial in range(60):
    P = [5., 20., 100., 500.][trial % 4]; n = 14
    A = rng.normal(size=(n, 2 * n)); A *= np.sqrt((P - 1) / np.linalg.eigvalsh(A @ A.T)[-1]); c = rng.normal(size=2 * n) * [.1, 1, 4][trial % 3]
    b = rng.normal(size=n) * 5
    phi, d = (lambda t: np.logaddexp(0, 4 * t) / 4, lambda t: 1 / (1 + np.exp(-np.clip(4 * t, -500, 500)))) if trial % 2 else (lambda t: .5 * np.maximum(t, 0) ** 2, lambda t: np.maximum(t, 0))
    f = lambda y: .5 * y @ y - b @ y + phi(A.T @ y - c).sum(); g = lambda y: y - b + A @ d(A.T @ y - c)

    def argmin(V, z):
        for _ in range(3):
            R = minimize(lambda q: f(V @ q), z, jac=lambda q: V.T @ g(V @ q), method='BFGS', options=dict(gtol=1e-11, maxiter=2000)); z = R.x
        # Newton polishing with a difference quotient of the gradient
        for _ in range(8):
            G0 = V.T @ g(V @ z); H = np.array([(V.T @ g(V @ (z + 1e-6 * e)) - G0) / 1e-6 for e in np.eye(len(z))]); z = z - np.linalg.solve((H + H.T) / 2, G0)
        return z
    xs = argmin(np.eye(n), np.zeros(n)); fs = f(xs); ga = (np.sqrt(8 * P + 1) + 3) / (2 * P - 2)
    x = np.zeros(n); z = x.copy(); V = np.zeros((n, 0)); old = None
    for k in range(9):
        gk = g(x); z = z / (1 + ga) + ga / (1 + ga) * x - (ga + 2) / (ga * P) * gk
        L = f(x) - fs - gk @ gk / (2 * P) + .5 * (z - xs) @ (z - xs)
        if old is not None: worst = max(worst, ((1 + ga) * L - old) / old); cnt += 1
        if gk @ gk < 1e-7 * (b @ b) or L < 1e-7 * f(np.zeros(n)) - 1e-7 * fs: break
        old = L; v = gk - V @ (V.T @ gk); v -= V @ (V.T @ v); V = np.c_[V, v / np.linalg.norm(v)]; x = V @ argmin(V, V.T @ x)
print('steps tested %d, largest relative increase of the scaled Lyapunov function %.2e (has to be <= 0)' % (cnt, worst)); assert worst <= 1e-6
