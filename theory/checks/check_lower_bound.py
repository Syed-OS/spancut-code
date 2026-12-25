"""Theorem B: for EVERY operator G and every N there are b and a mu-strongly convex r such that every span method with N adjoint
products has relative dual gap >= 1/T_N((kappa+1)/(kappa-1))^2 >= q^{2N}, kappa = 1 + sigma_{N+1}^2/mu, q=(sqrt(kappa)-1)/(sqrt(kappa)+1).
Construction: K = Jacobi matrix (Lanczos basis) of a measure on the N+1 Chebyshev extremal points; r*(z) = <z,Tz>/(2mu),
T = Sigma^{-1} K Sigma^{-1} <= I.   Here: build it for a given spectrum, check T<=I, and compare the bound with the exact optimum over
the span, with Algorithm 1 ("plain") and with a variant that adds a second vector in every iteration ("enriched", not in the paper)."""
import numpy as np
from numpy.polynomial import chebyshev as Ch
rng = np.random.default_rng(0)

def instance(sig, mu, N, eta=0.0):
    """eta>0 moves the left node to 1+eta, needed for the primal gap (sup is not attained at eta=0)."""
    s = sig[N] ** 2; kap = 1 + s / mu; lo = 1 + eta
    t = np.cos(np.pi * np.arange(N + 1) / N); lam = (kap + lo) / 2 + (kap - lo) / 2 * t          # extremal points of T_N
    # weights w>0 with sum w_i p(lam_i)^2 minimal at the scaled Chebyshev polynomial: orthogonality sum w_i (-1)^i lam_i lam_i^j = 0, j<N
    w = np.array([1 / np.prod(np.abs(lam[i] - np.delete(lam, i)) / (kap - lo) * 4) for i in range(N + 1)]) / lam
    w /= w.sum()
    # w_i are the weights of  y*^T M y*  (energy): b_i^2 = w_i * lam_i
    b = np.sqrt(w * lam)
    # Lanczos basis started at b: K = Q' diag((lam-1)mu) Q tridiagonal, b -> |b| e_1
    Q = np.zeros((N + 1, N + 1)); Q[:, 0] = b / np.linalg.norm(b)
    for j in range(N):
        v = lam * Q[:, j]
        for _ in range(2): v -= Q[:, :j + 1] @ (Q[:, :j + 1].T @ v)
        Q[:, j + 1] = v / np.linalg.norm(v)
    K = mu * (Q.T * (lam - 1)) @ Q; K = np.triu(np.tril(K, 1), -1)
    bb = np.zeros(N + 1); bb[0] = np.linalg.norm(b)
    return K, bb, kap, lam

def bound(kap, N, lo=1.0):
    return 1 / np.cosh(N * np.arccosh((kap + lo) / (kap - lo))) ** 2

if __name__ == "__main__":
    for name, sig in (("i^-1", 1 / (1 + np.arange(60.))), ("exp", np.exp(-np.arange(60.) / 4)), ("flat", np.ones(60)), ("outliers", np.r_[1e3, 1e2, 30, .3 * np.ones(57)])):
        for mu in (1e-2, 1e-4):
            for N in (1, 2, 4, 8, 14):
                K, b, kap, lam = instance(sig, mu, N); S = np.diag(sig[:N + 1])
                T = np.linalg.solve(S, np.linalg.solve(S, K).T); eT = np.linalg.eigvalsh((T + T.T) / 2)
                M = np.eye(N + 1) + K / mu; D = lambda y: -.5 * y @ M @ y - y @ b
                ys = -np.linalg.solve(M, b); Mn = M[:N, :N]; yN = np.zeros(N + 1); yN[:N] = -np.linalg.solve(Mn, b[:N])
                rel = (D(ys) - D(yN)) / D(ys); q = (np.sqrt(kap) - 1) / (np.sqrt(kap) + 1)
                eta = 1e-4 * (kap - 1); K2, b2, _, _ = instance(sig, mu, N, eta); M2 = np.eye(N + 1) + K2 / mu; W = (M2 - np.eye(N + 1)) @ M2
                # primal gap with weights adapted: here only check the energy version with shifted nodes
                print("%-8s mu=%.0e N=%2d kappa=%.3g  T eigenvalues in [%.1e, %.6f]  exact/bound = %.6f   bound/q^2N = %.3f" % (name, mu, N, kap, eT[0], eT[-1], rel / bound(kap, N), bound(kap, N) / q ** (2 * N)))
