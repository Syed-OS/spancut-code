"""Exact rate of exact subspace minimization for I <= Hessian <= P I, every P > 1 (theorem `sharp`): r = 1 - s^2 with the root s of P^2 s^4 + 2 P s^3 - 2 P s - 2 P + 1 = 0.
(a) symbolic: the identities of the proof;  (b) all interpolation inequalities of the finite construction in exact form with 60 digits, many P and N;
(c) the method itself on the function built from the data (nested proximal step: small quadratic programs), iterates compared with the construction;
(d) the threshold of the conjecture of Drori and Taylor: r <= 1 - sqrt(2/P) iff P >= 2/s_c^4, s_c^3 + 4 s_c^2 = 4."""
import numpy as np
import sympy as sp
from mpmath import mp, mpf, findroot, sqrt as msqrt


def symbolic():
    s, a, n = sp.symbols('s a n', positive=True); rn, mn = sp.symbols('rn mn')           # rn = r^n, mn = (1-s)^n
    P = (1 + (1 + s) * a) / s ** 2; z = a + 1; h = (1 - s) / (2 * s); X = h * a ** 2 + z ** 2 / s ** 2
    rel = s ** 2 * a ** 2 - 2 * (1 - s) * (1 + (1 + s) * a)                              # = 0: the relation between s and a
    quart = P ** 2 * s ** 4 + 2 * P * s ** 3 - 2 * P * s - 2 * P + 1
    red = lambda e: sp.simplify(sp.rem(sp.Poly(sp.numer(sp.together(e)), a), sp.Poly(rel, a)).as_expr())
    assert red(quart) == 0
    f = P * z - X / 2 - P / 2                                                            # F_0/c, gamma = P, c = P/(P-1)
    W = h * a ** 2 * (1 + rn - 2 * mn) + z ** 2 * (1 - rn) / s ** 2 - 2 * z * a * (rn - mn) / s
    v = z - mn * a
    S1 = f * (1 - rn) - W / 2 - P * (1 + rn) / 2 + v                                      # pair (t, t+n), divided by c
    S2 = P * v - W / 2 - P * (1 + rn) / 2 - f * (1 - rn)                                  # pair (t+n, t)
    assert red(S1.subs({rn: 1 - s ** 2, mn: 1 - s})) == 0                                 # tight for n = 1
    assert sp.simplify(S1.subs({rn: 1, mn: 1}) - (1 - P)) == 0                            # negative for n = 0
    lim = sp.simplify(s ** 2 * S1.subs({rn: 0, mn: 0}))                                   # n -> infinity, also the pair (t, *)
    assert red(lim - (1 + s) * (1 - s) * (1 - s + a) / s) == 0                             # positive
    assert sp.simplify(S2 - (rn - mn) * a * (P + 1 / s + a * (1 + s) / (2 * s))) == 0      # nonnegative
    assert sp.simplify(P * z - X / 2 - P / 2 - f) == 0                                     # pair (*, t) is tight by the choice of f
    # closed form of W_n against the definition
    for k in range(1, 5):
        m, r = 1 - s, 1 - s ** 2
        d = h * (1 - m ** k) ** 2 * a ** 2 + sum(r ** l * (z - m ** (k - l) * a) ** 2 for l in range(k))
        assert sp.simplify(d - W.subs({rn: r ** k, mn: m ** k})) == 0
    print('(a) all identities verified symbolically')


def data(P, N):
    P = mpf(P); q = lambda s: P ** 2 * s ** 4 + 2 * P * s ** 3 - 2 * P * s - 2 * P + 1; lo, hi = mpf(0), mpf(1)
    for _ in range(int(3.4 * mp.dps) + 10): lo, hi = ((lo + hi) / 2, hi) if q((lo + hi) / 2) < 0 else (lo, (lo + hi) / 2)
    s = (lo + hi) / 2
    a = (P * s ** 2 - 1) / (1 + s); z = a + 1; m = 1 - s; r = 1 - s ** 2; c = P / (P - 1); X = m / (2 * s) * a ** 2 + z ** 2 / s ** 2; F0 = c * (P * z - X / 2 - P / 2)
    zeta = [z * r ** (mpf(j) / 2) for j in range(N + 1)] + [z * msqrt(r ** (N + 1)) / s]
    xs = [[(m ** (t - j) * a * r ** (mpf(j) / 2) if j < t else zeta[j]) for j in range(N + 2)] for t in range(N + 1)]
    gs = [[P * r ** (mpf(t) / 2) if j == t else mpf(0) for j in range(N + 2)] for t in range(N + 1)]; Fs = [F0 * r ** t for t in range(N + 1)]
    o = [mpf(0)] * (N + 2); return s, r, xs + [o], gs + [o], Fs + [mpf(0)]


def pairs(P, N):
    s, r, x, g, F = data(P, N); p = 1 / (mpf(P) - 1); dot = lambda u, v: sum(i * j for i, j in zip(u, v)); sub = lambda u, v: [i - j for i, j in zip(u, v)]
    worst = mpf(9)
    for i in range(N + 2):
        for j in range(N + 2):
            if i != j:
                d = sub(x[i], x[j]); e = sub(sub(g[i], g[j]), d); scale = r ** min(i if i <= N else 9 * N, j if j <= N else 9 * N) * F[0]
                worst = min(worst, (F[i] - F[j] - dot(g[j], d) - dot(d, d) / 2 - p / 2 * dot(e, e)) / scale)
    return s, r, worst


def run(P, N):
    """exact subspace minimization on phi(x) = |x|^2/2 + min_xi [conv hull of the data](xi) + (P-1)/2 |x-xi|^2, evaluated by its dual quadratic program"""
    import cvxpy as cp
    s, r, x, g, F = data(P, N); x, g, F = (np.array([[float(v) for v in q] for q in x]), np.array([[float(v) for v in q] for q in g]), np.array([float(v) for v in F]))
    L = P - 1; e = g - x; xi = x - e / L; ci = F - .5 * (x ** 2).sum(1) - (e ** 2).sum(1) / (2 * L); K = len(F); out = []
    for t in range(N + 1):                                                                 # joint minimization over y in the span (first t coordinates) and the hull weights
        lam = cp.Variable(K, nonneg=True); X = x[0] + (cp.hstack([cp.Variable(t), np.zeros(N + 2 - t)]) if t else np.zeros(N + 2))
        pr = cp.Problem(cp.Minimize(cp.sum_squares(X) / 2 + ci @ lam + L / 2 * cp.sum_squares(X - xi.T @ lam)), [cp.sum(lam) == 1]); pr.solve(solver=cp.CLARABEL, tol_gap_abs=1e-13, tol_gap_rel=1e-13, tol_feas=1e-13)
        out.append(pr.value)
    return float(r), np.array(out) / F[0]


if __name__ == '__main__':
    symbolic(); mp.dps = 60
    for P in ('1.001', '1.1', '1.5', '2', '2.5', '3', '3.0052', '4', '10', '100', '1e4', '1e8'):
        s, r, w = pairs(P, 25); assert w > -mpf(10) ** -45
        print('(b) P=%-7s s=%.6f r=%.6f 1-sqrt(2/P)=%.6f  smallest slack of all pairs, N=25: %.1e' % (P, s, r, 1 - msqrt(2 / mpf(P)), w))
    for P, N in ((1.5, 5), (2.5, 7), (10., 12), (100., 15)):
        r, q = run(P, N); err = np.abs(q / r ** np.arange(N + 1) - 1).max(); print('(c) P=%g N=%d: computed min over the span / r^t - 1: %.1e' % (P, N, err)); assert err < 1e-4
    sc = findroot(lambda s: s ** 3 + 4 * s ** 2 - 4, .9); Pc = 2 / sc ** 4
    for q, sign in ((mpf('.9999'), 1), (mpf('1.0001'), -1)): s, r, *_ = data(Pc * q, 1); assert sign * (r - (1 - msqrt(2 / (Pc * q)))) > 0
    print('(d) threshold of the conjecture: P_c = %.8f' % Pc)
