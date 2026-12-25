"""Constant C1 of |w| <= C1 |grad w| on the triangle (0,0),(1,0),(0,1) for w with mean zero on the edge y=0 (gives |grad(v-I_h v)| <= C1 h |v|_{H^2}).
P1 elements give lower estimates of C1; they should converge to 1/t, t + tan t = 0, t in (pi/2, pi), i.e. 0.49291."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
from scipy.optimize import brentq
t = brentq(lambda t: t * np.cos(t) + np.sin(t), 1.6, 3.1); print("1/t = %.5f" % (1 / t))
for n in (8, 16, 32, 64):
    idx = {}; [idx.setdefault((i, j), len(idx)) for j in range(n + 1) for i in range(n + 1 - j)]; h = 1 / n; T = []
    for j in range(n):
        for i in range(n - j):
            T.append((idx[i, j], idx[i + 1, j], idx[i, j + 1]))
            if i + j < n - 1: T.append((idx[i + 1, j + 1], idx[i, j + 1], idx[i + 1, j]))
    T = np.array(T); Ke = .5 * np.array([[2, -1, -1], [-1, 1, 0], [-1, 0, 1.]]); Me = h * h / 24 * (np.ones((3, 3)) + np.eye(3)); I = np.repeat(T, 3, 1).ravel(); J = np.tile(T, 3).ravel(); N = len(idx)
    K = sp.csr_matrix((np.tile(Ke.ravel(), len(T)), (I, J)), (N, N)); M = sp.csr_matrix((np.tile(Me.ravel(), len(T)), (I, J)), (N, N))
    e = np.zeros(N); e[[idx[i, 0] for i in range(n + 1)]] = h; e[[idx[0, 0], idx[n, 0]]] = h / 2       # mean over the edge
    # eliminate the constraint: w = u - mean_edge(u); Rayleigh quotient of |w|^2 / |grad u|^2 on u with u(0,0)=0
    f = np.arange(N) != idx[0, 0]; Kf = spl.splu(K[f][:, f].tocsc()); one = np.ones(N)
    def op(z):
        u = np.zeros(N); u[f] = z; w = u - e @ u; r = M @ w; r = r - e * (one @ r); return r[f]
    L = spl.LinearOperator((N - 1, N - 1), lambda z: Kf.solve(op(z)), dtype=float); z = np.random.default_rng(0).standard_normal(N - 1)
    for _ in range(60): z = L @ z; z /= np.linalg.norm(z)
    u = np.zeros(N); u[f] = z; print(n, "C1 >= %.5f" % np.sqrt((z @ op(z)) / (u @ (K @ u))))
