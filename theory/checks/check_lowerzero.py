"""mu = 0 lower bound: build the instance (V-version with kernel, LMO version without), check x* in C, F* = 0, sharpness, and run span methods."""
import numpy as np
from scipy.linalg import sqrtm, null_space
from scipy.optimize import minimize


def jacobi(nodes, w):
    n = len(nodes); Q = np.zeros((n, n)); q = np.sqrt(w / w.sum())
    for j in range(n):
        Q[:, j] = q; z = nodes * q
        for _ in range(3): z = z - Q[:, :j + 1] @ (Q[:, :j + 1].T @ z)
        q = z / np.linalg.norm(z) if j < n - 1 else q
    return np.triu(np.tril(Q.T @ (nodes[:, None] * Q), 1), -1), np.sqrt(w.sum())

rng = np.random.default_rng(1); worst = np.inf
for N, R in ((1, 1.), (3, 2.), (6, .7), (10, 1.)):
    n = N + 1; sig = np.sort(np.exp(rng.uniform(-1, 3, n)))[::-1]; s = sig[-1] ** 2; bound = s * R * R / (2 * (2 * N + 1) ** 2)
    kapi = s * np.cos(np.arange(n) * np.pi / (2 * N + 1)) ** 2
    om = np.array([1 / (kapi[i] ** 1.5 * np.prod([abs(kapi[i] - kapi[j]) / s for j in range(n) if j != i])) for i in range(n)]); om /= om.sum()
    K, beta = jacobi(kapi, om * kapi * R * R); b = beta * np.eye(n)[0]; ys = np.linalg.solve(K, b); Sg = np.diag(sig)
    # ---- version 1: C = T^{1/2} ball, G = Sigma
    T = K / sig[:, None] / sig; Th = np.real(sqrtm(T)); xs = T @ (sig * ys)
    inC = np.linalg.norm(np.linalg.solve(Th, xs)) / R
    lmo = lambda z: -R * (T @ z) / np.sqrt(z @ T @ z)
    F1 = lambda x: .5 * np.sum((sig * x - b) ** 2)
    X = [np.zeros(n)]; vals = {}                                                          # fully corrective conditional gradient
    xk = X[0]
    for t in range(N):
        X.append(lmo(sig * (sig * xk - b))); A = np.array(X).T
        f = lambda c: F1(A @ c); res = minimize(f, np.r_[np.zeros(len(X) - 1), 1.], jac=lambda c: A.T @ (sig * (sig * (A @ c) - b)), method="SLSQP", bounds=[(0, None)] * len(X),
                                               constraints=[dict(type="ineq", fun=lambda c: 1 - c.sum(), jac=lambda c: -np.ones(len(c)))], options=dict(maxiter=500, ftol=1e-14)); xk = A @ res.x
    vals["fc-CG"] = F1(xk)
    # best conceivable point of the span (upper limit for all methods of the class), feasible or not
    P = T @ Sg[:, :N]; vals["best of span, LMO"] = F1(P @ np.linalg.lstsq(Sg @ P, b, rcond=None)[0])
    # ---- version 2: C = V cap ball, G = [Sigma 0]
    C = np.linalg.solve(Sg, np.real(sqrtm(K))); Cp = np.real(sqrtm(np.eye(n) - C.T @ C + 0j)); W = np.r_[C, Cp]; PV = W @ W.T; G = np.c_[Sg, np.zeros((n, n))]
    xs2 = PV @ G.T @ ys; F2 = lambda x: .5 * np.sum((G @ x - b) ** 2)
    proj = lambda x: (lambda p: p * min(1, R / max(np.linalg.norm(p), 1e-300)))(PV @ x)
    L = np.linalg.norm(G @ W, 2) ** 2; x = z = np.zeros(2 * n); tk = 1.
    for t in range(N):                                                                    # FISTA, projections onto C
        xn = proj(z - G.T @ (G @ z - b) / L); tn = (1 + np.sqrt(1 + 4 * tk * tk)) / 2; z = xn + (tk - 1) / tn * (xn - x); x, tk = xn, tn
    vals["FISTA"] = F2(x)
    x = np.zeros(2 * n)
    for t in range(N): x = proj(x - G.T @ (G @ x - b) / L)
    vals["proj. gradient"] = F2(x)
    # subspace method with a small nu (scheme of the mu = 0 theorem, one stage), r_nu = nu/2|x|^2 + indicator of C
    for nu in (s * 1e-1, s * 1e-2, s * 1e-3):
        V = (b / np.linalg.norm(b))[:, None]; xh = np.zeros(2 * n); rh = -b
        for t in range(N):
            xy = lambda y: proj(-G.T @ y / nu)
            fD = lambda c: (.5 * c @ c + c @ (V.T @ b) - (nu / 2 * xy(V @ c) @ xy(V @ c) + (V @ c) @ (G @ xy(V @ c))), c + V.T @ (b - G @ xy(V @ c)))
            c = minimize(fD, np.zeros(V.shape[1]), jac=True, method="BFGS", options=dict(gtol=1e-13, maxiter=2000)).x; x1 = xy(V @ c); r1 = G @ x1 - b
            obj = lambda th: F2(xh + th * (x1 - xh)) + nu / 2 * np.sum((xh + th * (x1 - xh)) ** 2); d = x1 - xh; th = -((G @ d) @ (G @ xh - b) + nu * xh @ d) / (np.sum((G @ d) ** 2) + nu * d @ d + 1e-300)
            xh = xh + min(1, max(0, th)) * d; v = r1 - V @ (V.T @ r1); v -= V @ (V.T @ v)
            if np.linalg.norm(v) > 1e-10 * np.linalg.norm(b): V = np.c_[V, v / np.linalg.norm(v)]
        vals["subspace nu=%.0e s" % (nu / s)] = F2(xh)
    Q = np.linalg.qr(PV @ G.T[:, :N])[0]; vals["best of span, proj"] = F2(Q @ np.linalg.lstsq(G @ Q, b, rcond=None)[0])
    print("N=%d  |x*|_C = %.6f (LMO) %.6f (V), F(x*) = %.0e %.0e; F/bound:" % (N, inC, np.linalg.norm(xs2) / R, F1(xs), F2(xs2)), "  ".join("%s %.4f" % (k, v / bound) for k, v in vals.items()))
    worst = min(worst, min(vals.values()) / bound)
print("smallest F(x_N)/bound = %.6f (must be >= 1; the span optimum attains it)" % worst)
