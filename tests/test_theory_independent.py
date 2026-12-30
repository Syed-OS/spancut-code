"""Independent numerical check of the basic inequalities behind Section 3 of the paper.  The numbers in the comments are internal ones.

Self-contained: own primal active-set box-QP solver, own implementation of the method
(window m or full memory), own evaluation of h_t, p_t, theta.  Nothing is imported from the package.
"""
import numpy as np
import pytest
from math import cos, pi, log, sqrt, exp


# ------------------------------------------------------------------------- solver
def boxqp(K, q, l, u, x0=None, maxit=3000):
    """min x'Kx/2 + q'x on l<=x<=u, K positive definite; primal active set, KKT to rounding."""
    n = len(q)
    x = np.clip(np.zeros(n) if x0 is None else x0, l, u).astype(float)
    W = np.zeros(n, int)
    W[x <= l] = -1
    W[(x >= u) & (W == 0)] = 1
    scale = 1.0 + np.abs(q).max() + np.abs(K).max()
    for _ in range(maxit):
        fr = W == 0
        z = x.copy()
        if fr.any():
            z[fr] = np.linalg.solve(K[np.ix_(fr, fr)], -(q[fr] + K[np.ix_(fr, ~fr)] @ x[~fr]))
        d = z - x
        a, idx = 1.0, -1
        for i in np.where(fr)[0]:
            if z[i] < l[i] and (l[i] - x[i]) / d[i] < a:
                a, idx = (l[i] - x[i]) / d[i], i
            elif z[i] > u[i] and (u[i] - x[i]) / d[i] < a:
                a, idx = (u[i] - x[i]) / d[i], i
        x = x + a * d
        if idx >= 0:
            low = d[idx] < 0
            x[idx] = l[idx] if low else u[idx]
            W[idx] = -1 if low else 1
            continue
        g = K @ x + q
        viol = np.where(W == -1, -g, np.where(W == 1, g, -np.inf))
        j = int(np.argmax(viol))
        if viol[j] <= 1e-14 * scale:
            return x
        W[j] = 0
    raise RuntimeError("active set did not converge")


def orth(cols, tol=1e-11):
    Q = []
    for c in cols:
        nc = np.linalg.norm(c)
        if nc == 0:
            continue
        c = c / nc
        for _ in range(3):
            for q in Q:
                c = c - q * (q @ c)
        r = np.linalg.norm(c)
        if r > tol:
            Q.append(c / r)
    return Q


class Prob:
    """F(x) = |Gx-b|^2/2 + sum M_i x_i^2/2 + c'x on the box [l,u];  M = mu (scalar) or a vector >= 0."""

    def __init__(s, G, b, M, c, l, u):
        s.G, s.b, s.c, s.l, s.u = (np.asarray(a, float) for a in (G, b, c, l, u))
        s.M = np.ones(s.G.shape[1]) * np.asarray(M, float)

    def r(s, x):
        return .5 * (s.M * x) @ x + s.c @ x

    def F(s, x):
        e = s.G @ x - s.b
        return .5 * e @ e + s.r(x)

    def xofy(s, y):
        z = s.G.T @ y + s.c
        with np.errstate(divide="ignore", invalid="ignore"):
            x = np.where(s.M > 0, -z / np.where(s.M > 0, s.M, 1), np.where(z > 0, s.l, s.u))
        return np.clip(x, s.l, s.u)

    def D(s, y):
        x = s.xofy(y)
        return -.5 * y @ y - y @ s.b + s.r(x) + (s.G.T @ y) @ x

    def argmodel(s, Q, x0=None):
        B = np.array(Q).reshape(len(Q), len(s.b))
        BG, Bb = B @ s.G, B @ s.b
        return boxqp(BG.T @ BG + np.diag(s.M), s.c - BG.T @ Bb, s.l, s.u, x0)

    def m(s, Q, x):
        return .5 * sum((q @ (s.G @ x - s.b)) ** 2 for q in Q) + s.r(x)

    def opt(s):
        x = boxqp(s.G.T @ s.G + np.diag(s.M), s.c - s.G.T @ s.b, s.l, s.u)
        return x, s.F(x)


def inv_p(Q, G, M):
    """1/p for the last vector of Q: p = min |v+z|^2 + |M^{-1/2}G'(v+z)|^2 over z in span(Q[:-1])."""
    B = np.array(Q) @ G
    ker = M <= 0
    A = np.eye(len(Q)) + (B[:, ~ker] / M[~ker]) @ B[:, ~ker].T
    N = np.eye(len(Q))
    if ker.any():
        _, sv, Vt = np.linalg.svd(B[:, ker].T)
        N = Vt[int(np.sum(sv > 1e-10)):].T          # coefficients alpha with (G'Q alpha)_ker = 0
    if N.shape[1] == 0:
        return 0.
    e = N[-1]
    return float(e @ np.linalg.solve(N.T @ A @ N, e))


def run(P, x1, S1=None, m=None, T=40, relstop=1e-11, drop_y=False):
    G, b, M = P.G, P.b, P.M
    xh = np.array(x1, float)
    a = G @ xh - b
    Q = orth([a] + ([] if S1 is None else list(S1)))
    U = P.F(xh)
    x = P.argmodel(Q)
    L = P.m(Q, x)
    out = []
    g1, scale = U - L, max(1e-300, abs(U), abs(U - L))
    for t in range(1, T + 1):
        r = G @ x - b
        y = sum((q * (q @ r) for q in Q), np.zeros(len(b)))
        w = x - xh
        Gw = G @ w
        dl = np.linalg.norm(r - y)
        rec = dict(t=t, U=U, L=L, g=U - L, d=dl, xh=xh.copy(), x=x.copy(), y=y, Q=list(Q), w=w, a=a.copy(), r=r)
        out.append(rec)
        if U - L <= relstop * max(g1, 1e-3 * scale) or dl <= 1e-9 * (np.linalg.norm(r) + 1e-300):
            break
        v = (r - y) / dl
        for q in Q:
            v = v - q * (q @ v)
        v /= np.linalg.norm(v)
        den = (M * w) @ w + Gw @ Gw
        slope = a @ Gw + (M * xh) @ w + P.c @ w
        e = min(1., max(0., -slope / den))
        reset = (m is not None) and ((t - 1) % m == 0)
        if reset:
            Q2 = orth([a, r]) if drop_y else orth([y, a]) + [v]
        else:
            Q2 = Q + [v]
        rec.update(h=dl ** 2 / den, ip=inv_p(Q2, G, M), e=e, v=v, Q2=Q2)
        xh, a, Q = xh + e * w, a + e * Gw, Q2
        U = min(U, P.F(xh))
        x = P.argmodel(Q, x)
        L = P.m(Q, x)
        rec.update(g2=U - L, U2=U, L2=L)
    return out


def theta(h, ip):
    return 2 * h * (1 - ip) / (1 + h + np.sqrt((1 - h) ** 2 + 4 * h * ip))


def sig2(G, pad=80):
    return np.r_[np.linalg.svd(G, compute_uv=False) ** 2, np.zeros(pad)]


def rand_problem(rng, nmax=8, mu=None):
    n, mm = rng.integers(2, nmax + 1), rng.integers(2, nmax + 2)
    G = rng.standard_normal((mm, n)) @ np.diag(10. ** rng.uniform(-1.5, 1, n))
    mu = 10. ** rng.uniform(-2, 0) if mu is None else mu
    b = rng.standard_normal(mm) * 10 ** rng.uniform(-1, 1)
    c = rng.standard_normal(n) * 10 ** rng.uniform(-2, 1) * rng.integers(0, 2)
    u = 10 ** rng.uniform(-1.5, 1, n)
    l = -u * rng.integers(0, 2, n)
    return Prob(G, b, mu, c, l, u), l + (u - l) * rng.random(n)


def good(o, tol=1e-7):
    return [r for r in o if "g2" in r and r["g"] > tol * o[0]["g"]]


# ------------------------------------------------------------------------- Lemma 1
def test_lemma1_exact_equality_example():
    P = Prob([[1, 1], [1, 2]], [1, 0], 1., [-sqrt(2), 0], [0, -1], [1, 1])
    r = run(P, [0, 0])[0]
    assert abs(r["h"] - 1 / 3) < 1e-14 and abs(r["ip"] - 1 / 3) < 1e-14
    assert abs(r["g"] - sqrt(2)) < 1e-14
    assert abs(r["g2"] / r["g"] - (2 - sqrt(2)) / 3) < 1e-14
    assert abs(theta(r["h"], r["ip"]) - (2 - sqrt(2)) / 3) < 1e-15


def test_lemma1_family_reaches_thetabar():
    for tau in (0., 1., 10., 1000.):
        d, B = 1 + 2 * tau, 1 + tau ** 2 + (1 + tau) ** 2
        h = d * d / (B + d * d)
        th = theta(h, 1 / 3)
        nu = d * d / (2 * h) * (1 + h - 2 * th) - .5 * B
        assert nu > 0
        P = Prob([[1, 1], [1, 2]], [1 + tau, 0], 1., [-1 - nu, -tau], [-1e6, -1e6], [1, 1e6])
        r = run(P, [0, 0])[0]
        assert abs(r["g2"] / r["g"] - th) < 1e-9
    assert abs(th - 1 / 3) < 1e-6            # thetabar(3) = 1/3 < 1 - 3^{-1/2} = 0.4226


def test_one_step_windows_determinants_theorems12():                    # Lemmas 1,3; Theorems 1,2,2+
    rng = np.random.default_rng(0)
    nsteps = 0
    for tr in range(900):
        P, x1 = rand_problem(rng)
        mu, m = P.M[0], [None, 1, 2, 3, 5][tr % 5]
        st = good(run(P, x1, m=m))
        if not st:
            continue
        s2, g1 = sig2(P.G), st[0]["g"]
        for r in st:
            nsteps += 1
            g, g2, h, ip, d2 = r["g"], r["g2"], r["h"], r["ip"], r["d"] ** 2
            assert 0 < h < 1 and 0 < ip < 1
            assert h + ip <= 1 + 1e-9                                                # Lemma 1+
            for th in (0., .1, .3, .6, .9, 1.):
                assert g2 <= th * g + d2 / 2 * ((1 - th) * (1 - th / h) - ip) + 1e-9 * g1
            th = theta(h, ip)
            assert g2 <= th * g + 1e-9 * g1
            assert th <= min(1 - sqrt(ip), h * (1 - ip)) + 1e-12
            assert th <= 1 - ip * (1 + sqrt(4 / ip - 3)) / 2 + 1e-9
            assert g2 <= g + 1e-9 * g1                                               # gap never increases
            assert r["L2"] >= r["L"] + d2 * ip / 2 - 1e-9 * (abs(r["L"]) + g1)
            # vectors kept in S_{t+1}
            for vec in (r["y"], r["a"], r["r"], P.G @ (r["xh"] + r["e"] * r["w"]) - P.b):
                res = vec - sum(q * (q @ vec) for q in r["Q2"])
                assert np.linalg.norm(res) <= 1e-8 * (1 + np.linalg.norm(vec))
            assert abs(P.D(r["y"]) - r["L"]) <= 1e-9 * (abs(r["L"]) + g1)            # strong duality
        # Lemma 3 on whole windows and on random subsets
        win = len(st) if m is None else m
        for j in range(0, len(st), win):
            W = st[j:j + win]
            for _ in range(4):
                Tset = [r for r in W if rng.random() < .7]
                k = len(Tset)
                if k == 0:
                    continue
                assert sum(-log(r["ip"]) for r in Tset) <= np.sum(np.log1p(s2[:k] / mu)) + 1e-7
                if s2[k - 1] > 1e-10 * s2[0]:
                    assert sum(log(r["h"]) for r in Tset) <= np.sum(np.log(s2[:k] / (mu + s2[:k]))) + 1e-6
        # Theorem 1
        def lt(k):
            if k == 0:
                return 0.
            if s2[k - 1] <= 1e-10 * s2[0]:
                return -np.inf
            Gam = exp(np.mean(np.log(mu + s2[:k])))
            return k * log(theta(exp(np.mean(np.log(s2[:k]))) / Gam, mu / Gam))
        N = len(st)
        gN = max(st[-1]["g2"], 1e-300)
        bound = lt(N) if m is None else (sum([lt(m)] * (N // m)) + lt(N % m))
        if gN > 1e-7 * g1:
            assert log(gN / g1) <= bound + 1e-6
        # Theorem 2, 2+, bad-step count
        eps = gN / g1
        if eps > 1e-7:
            for k in range(0, 7):
                Dk = np.sum(np.log((mu + s2[:k]) / (mu + s2[k])))
                Pk = (mu + s2[k]) / mu
                win = N if m is None else m
                if win > Dk / 2:
                    assert N <= Dk / 2 + win / (win - Dk / 2) * sqrt(Pk) * log(1 / eps) + 1e-6 or m is None
                if m is None:
                    assert N <= Dk / 2 + sqrt(Pk) * log(1 / eps) + 1e-6              # Theorem 2+
                    assert N <= k + Pk * log(1 / eps) + 1e-6
                    for c in (1.2, 2., exp(1)):
                        bad = sum(1 / r["ip"] > c * Pk * (1 + 1e-9) for r in st)
                        assert bad <= Dk / log(c) + 1e-9
    assert nsteps > 2000


def test_adversarial_local_search():
    """Local optimisation over (G,b,c,box,x1): ratio g_{t+1}/(theta g_t) must not exceed 1."""
    rng = np.random.default_rng(3)
    best = 0.

    def f(z, n, mm):
        P = Prob(z[:n * mm].reshape(mm, n), z[n * mm:n * mm + mm], 1., z[n * mm + mm:n * mm + mm + n],
                 np.zeros(n), np.ones(n))
        o = run(P, 1 / (1 + np.exp(-z[-n:])), T=3)
        rat = [0.]
        for r in o:
            if "g2" in r and r["g"] > 1e-5 * o[0]["g"]:
                th = theta(r["h"], r["ip"])
                assert r["g2"] <= th * r["g"] + 1e-10 * (abs(r["U"]) + abs(r["L"]) + o[0]["g"])
                if th > 1e-3:
                    rat.append(r["g2"] / (th * r["g"]))
        return max(rat)
    for _ in range(6):
        n, mm = 3, 3
        z = max((rng.standard_normal(n * mm + mm + 2 * n) * 3 for _ in range(30)), key=lambda z: f(z, n, mm))
        v, s = f(z, n, mm), .5
        for _ in range(500):
            z2 = z + s * rng.standard_normal(len(z)) * (rng.random(len(z)) < .4)
            v2 = f(z2, n, mm)
            z, v, s = (z2, v2, min(1, 1.4 * s)) if v2 > v else (z, v, max(1e-5, .97 * s))
        best = max(best, v)
        assert v <= 1 + 1e-7
    assert best > .98                         # the inequality is (nearly) attained by the search


# ------------------------------------------------------------------------- Lemma 2 and scalar facts
def test_lemma2_and_scalar_inequalities():
    rng = np.random.default_rng(4)
    z, v = -10 ** rng.uniform(-3, 1.3, (2, 200000)), 10 ** rng.uniform(-3, 1.3, (2, 200000))
    f = lambda z, v: np.log(theta(np.exp(z), np.exp(-v)))
    assert np.all(f(z.mean(0), v.mean(0)) >= .5 * (f(z[0], v[0]) + f(z[1], v[1])) - 1e-10)
    assert np.all(f(z.max(0), v.max(0)) >= np.maximum(f(z[0], v[0]), f(z[1], v[1])) - 1e-10)
    # concavity persists for h > 1 (z > 0): assumption z<=0 is not needed
    z2 = rng.uniform(-3, 3, (2, 200000))
    F = lambda z, v: np.log(((1 + np.exp(z)) - np.sqrt((1 - np.exp(z)) ** 2 + 4 * np.exp(z - v))) / 2)
    v2 = rng.uniform(.2, 6, (2, 200000))
    assert np.all(F(z2.mean(0), v2.mean(0)) >= .5 * (F(z2[0], v2[0]) + F(z2[1], v2[1])) - 1e-10)
    p = 1 + np.exp(np.linspace(-15, 14, 100001))
    d = (1 + np.sqrt(4 * p - 3)) / (2 * p)
    assert np.allclose(1 - d, theta(1 - 1 / p, 1 / p), atol=1e-12)
    assert np.all(-np.log1p(-d) >= p ** -.5 + 1 / p)                                 # scalar lemma
    for a in (.5, 1, 2, 4):                                                          # D_k <= a k
        for k in range(1, 60):
            assert a * np.sum(np.log((k + 1) / np.arange(1, k + 1))) <= a * k


# ------------------------------------------------------------------------- Lemma 3 : sharp, and false across a reset
def sharp_simplex(s2, mu, ratio=.05):
    """r = mu/2|x|^2 - c'x on conv{0,x_2,..,x_{k+1}}: both products of Lemma 3 are attained."""
    k = len(s2)
    c = np.ones(k)
    for i in range(1, k):
        c[i] = c[i - 1] * ratio * s2[i - 1] * mu * min(1, mu) / (mu + s2[i - 1]) ** 2
    wp = c / (s2 + mu)
    om = .5 * (wp + c / mu)
    V = np.zeros((k + 1, k))
    for j in range(k):
        V[j + 1, :j] = wp[:j]
        V[j + 1, j] = om[j]
    return c, wp, om, V


@pytest.mark.parametrize("s2,mu", [((4., 2., 1.), 1.), ((1., 1., 1., 1.), .5), ((9., 1., .25), 1.)])
def test_lemma3_attained(s2, mu):
    s2 = np.array(s2)
    k = len(s2)
    c, wp, om, V = sharp_simplex(s2, mu)
    lp = lh = 0.
    for s in range(k):                                # step s+1: S = span{f_0,..,f_s}, model minimiser V[s+1]
        x = V[s + 1]
        grad = np.r_[s2[:s], np.zeros(k - s)] * x + mu * x - c
        assert np.all((V - x) @ grad >= -1e-15)       # optimality over the polytope (checked at its vertices)
        xh = np.r_[wp[:s], np.zeros(k - s)]
        w = x - xh
        e = -((s2 * xh + mu * xh - c) @ w) / ((s2 + mu) * w @ w)
        assert 0 < e < 1 and np.allclose(xh + e * w, np.r_[wp[:s + 1], np.zeros(k - s - 1)])
        lh += log(s2[s] * w[s] ** 2 / (mu * w @ w + (s2 * w) @ w))
        lp += log(1 + s2[s] / mu)                     # v_{s+1} = f_{s+1}, A diagonal
    assert abs(lh - np.sum(np.log(s2 / (mu + s2)))) < 1e-12
    assert abs(lp - np.sum(np.log1p(s2 / mu))) < 1e-12


def test_lemma3_false_with_reset_inside():
    G = np.array([[-2., 0, -1], [0, 0, -1], [0, 1, 0], [1, 2, 1]])
    P = Prob(G, [0, -1, 0, 1], 1., np.zeros(3), np.zeros(3), np.ones(3))
    st = good(run(P, np.zeros(3), m=1), 1e-6)
    s2 = sig2(G)
    k = len(st)
    assert k >= 4 and np.linalg.matrix_rank(G) == 3
    assert np.prod([1 / r["ip"] for r in st]) > 1.5 * np.prod(1 + s2[:k])
    assert np.prod([r["h"] for r in st]) > 1e-3 and np.prod(s2[:k]) < 1e-12          # right-hand side is 0


def test_gap_increases_if_y_is_dropped():
    G = np.array([[-2., -1, -20, -3], [1, -2, 20, -9], [1, 0, -10, -9], [0, 3, -20, 3]])
    P = Prob(G, [-2, 0, 0, -3], .01, [2, 1, -1, -2], np.zeros(4), 2 * np.ones(4))
    o = run(P, 2 * np.ones(4), m=1, T=8, drop_y=True)
    assert max(r["g2"] / r["g"] for r in o if "g2" in r) > 100
    o = run(P, 2 * np.ones(4), m=1, T=30)
    assert max(r["g2"] / r["g"] for r in good(o)) <= 1


# ------------------------------------------------------------------------- Theorem 3
def test_theorem3_sequences():
    rng = np.random.default_rng(6)
    for tr in range(60):
        n, mm = 6, 7
        G = rng.standard_normal((mm, n)) @ np.diag(3. ** -np.arange(n)) * 5
        S, steps, Lam, mus, logs = [], 0, 0., [], []
        for j in range(5):
            mu = 10 ** rng.uniform(-2, -.5)
            mus.append(mu)
            u = 10 ** rng.uniform(-1, .5, n)
            P = Prob(G, rng.standard_normal(mm), mu, rng.standard_normal(n) * .3, -u, u)
            o = run(P, rng.uniform(-u, u), S1=S)
            eps = 10 ** rng.uniform(-6, -1) * o[0]["g"]
            Nj = next(r["t"] for r in o if r["g"] <= eps or r is o[-1])
            steps += max(0, Nj - 2)
            Lam += log(o[0]["g"] / eps)
            S = o[Nj - 1]["Q"]
        mu, s2 = min(mus), sig2(G)
        for k in range(0, 7):
            Dk, Pk = np.sum(np.log((mu + s2[:k]) / (mu + s2[k]))), (mu + s2[k]) / mu
            assert steps <= Dk / 2 + sqrt(Pk) * Lam + 1e-9                           # Theorem 3+
            assert steps <= k + Pk * Lam + 1e-9


# ------------------------------------------------------------------------- Theorem 4
def test_theorem4_and_product_form_failure():
    rng = np.random.default_rng(7)
    used = 0
    for tr in range(500):
        P, x1 = rand_problem(rng, 7)
        mu, G = P.M[0], P.G
        o = run(P, x1)
        st = good(o, 1e-6)
        xs, Fs = P.opt()
        q = G.T @ (G @ xs - P.b) + mu * xs + P.c
        cn = np.linalg.norm(G, axis=0)
        for r in st:
            eta = max(Fs - r["L"], 0)
            I = np.abs(q) < cn * sqrt(2 * eta) * (1 + 1e-9)
            if I.all():
                continue
            used += 1
            tail = o[r["t"] - 1:]
            for s in tail:                       # decided coordinates of every later model step are final
                assert np.allclose(s["x"][~I], xs[~I], atol=1e-8 * (1 + np.abs(xs).max()))
            sI = sig2(G[:, I]) if I.any() else np.zeros(90)
            rk = int(np.sum(sI > 1e-10 * max(sI[0], 1e-300)))
            assert len(tail) - 1 <= rk + 1
            for N in range(1, len(tail)):
                Gam = exp(np.mean(np.log(mu + sI[:N])))
                gg = tail[N]["g"]
                assert gg <= max(0, 1 - sqrt(mu / Gam)) ** N * r["g"] + 1e-8 * o[0]["g"]
    assert used > 300
    # the h-half (product form, second claim of Theorem 2) does not transfer to G_I by the printed argument:
    G = np.array([[-2., 0], [2, 0], [-2, -2]])
    P = Prob(G, [-1, -1, 0], 1., [1, -7], [-1e3, 0], [1e3, 1])
    o = run(P, np.zeros(2))
    xs, Fs = P.opt()
    q = G.T @ (G @ xs - P.b) + xs + P.c
    assert abs(q[1]) >= np.linalg.norm(G[:, 1]) * sqrt(2 * (Fs - o[0]["L"]))         # coordinate 2 is decided
    # G_I = first column has rank 1, so (1-mu/Gamma_2)^2 prod sigma_i^2/(mu+sigma_i^2) = 0, but:
    assert o[2]["g"] / o[0]["g"] > .03


def test_theorem4_repaired_product_form():
    """Restarted average z_{t0+1} = x_{t0+1}: the h-half holds with G_I at the price of a factor P_0(G_I)-1."""
    rng = np.random.default_rng(14)
    used = 0
    for tr in range(400):
        P, x1 = rand_problem(rng, 7)
        mu, G = P.M[0], P.G
        o = run(P, x1)
        xs, Fs = P.opt()
        q = G.T @ (G @ xs - P.b) + mu * xs + P.c
        for r in good(o, 1e-4)[:3]:
            I = np.abs(q) < np.linalg.norm(G, axis=0) * sqrt(2 * max(Fs - r["L"], 0)) * (1 + 1e-9)
            tail = o[r["t"]:]
            if I.all() or not I.any() or len(tail) < 2:
                continue
            sI = sig2(G[:, I])
            z, C = tail[0]["xh"] * 0 + r["x"], (sI[0] / mu) * r["g"]
            assert P.F(z) - tail[0]["L"] <= C * (1 + 1e-9) + 1e-9 * o[0]["g"]
            for n, s in enumerate(tail[:-1], 1):
                w = s["x"] - z
                Gw = G @ w
                den = mu * w @ w + Gw @ Gw
                if den == 0:
                    break
                e = np.clip(-((G @ z - P.b) @ Gw + mu * z @ w + P.c @ w) / den, 0, 1)
                z = z + e * w
                fac = np.prod(sI[:n] / (mu + sI[:n]))
                assert P.F(z) - tail[n]["L"] <= C * fac * (1 + 1e-6) + 1e-8 * (1 + C)
                used += 1
    assert used > 100


# ------------------------------------------------------------------------- Theorem 5
def test_theorem5_stages():
    from scipy.optimize import minimize_scalar
    rng = np.random.default_rng(8)
    for tr in range(12):
        n = 8
        G = np.linalg.qr(rng.standard_normal((n, n)))[0] @ np.diag(np.arange(1, n + 1.) ** -1) @ np.linalg.qr(rng.standard_normal((n, n)))[0]
        b, c0, u = rng.standard_normal(n) * 2, np.zeros(n), np.ones(n)
        R2 = float(n)
        x = np.zeros(n)
        q = b / np.linalg.norm(b)
        D0 = lambda s: -.5 * s * s - s * (q @ b) - np.sum(np.abs(G.T @ q * s))
        L0 = -minimize_scalar(lambda s: -D0(s), bounds=(-50, 50), method="bounded", options=dict(xatol=1e-12)).fun
        g0 = .5 * b @ b - L0
        mu, S = g0 / (3 * R2), None
        Fex = lambda z: .5 * np.sum((G @ z - b) ** 2)
        lows, ups = [], []
        s2 = sig2(G)
        for k in range(7):
            P = Prob(G, b, mu, c0, -u, u)
            o = run(P, x, S1=S, T=60)
            tgt = .5 * mu * R2
            assert o[0]["g"] <= 7 * tgt * (1 + 1e-9)
            t = next((r["t"] for r in o if r["g"] <= tgt), None)
            if t is None:                      # delta_t = 0: x_{t+1} is exact, the averaged point moves there
                t = o[-1]["t"]
                assert o[-1]["d"] < 1e-8 and P.F(o[-1]["x"]) - o[-1]["L"] < 1e-9
                o[-1]["xh"] = o[-1]["x"]
            if t >= 3:
                assert t <= 2 + log(7) * exp(.5 * np.mean(np.log((mu + s2[:t - 2]) / mu))) + 1e-9
            r = o[t - 1]
            x, S = r["xh"], r["Q"]
            ups.append(Fex(x)); lows.append(r["L"] - tgt)
            assert Fex(x) - lows[-1] <= mu * R2 * (1 + 1e-9)
            mu /= 4
        assert max(lows) <= min(ups) + 1e-10


# ------------------------------------------------------------------------- Proposition 1
def tri(n, last=2.):
    M = 2 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)
    M[-1, -1] = last
    return M


def kgap(A, g, N):
    xs = np.linalg.solve(A, g)
    return .5 * g @ xs - .5 * g[:N] @ np.linalg.solve(A[:N, :N], g[:N]), xs @ xs


@pytest.mark.parametrize("N", [1, 2, 3, 5, 8, 13, 25])
def test_prop1(N):
    e1 = lambda n: np.r_[.25, np.zeros(n - 1)]
    gap, R2 = kgap(tri(2 * N + 1) / 4, e1(2 * N + 1), N)
    assert gap / R2 >= 3 / (32 * (N + 1) ** 2)
    assert abs(gap / R2 - 3 / (4 * (2 * N + 1) * (4 * N + 3))) < 1e-12
    A = tri(N + 1, 1.) / 4                                   # improved: dimension N+1 only
    gap, R2 = kgap(A, e1(N + 1), N)
    assert abs(gap / R2 - 1 / (8 * (N + 1) ** 2)) < 1e-12
    assert np.linalg.eigvalsh(A).max() <= 1
    # exact minimax value: N+1 Chebyshev nodes
    lam = np.cos(np.arange(N + 1) * pi / (2 * N + 1)) ** 2
    pN = (-1.) ** np.arange(N + 1) / ((2 * N + 1) * np.sqrt(lam))      # values p(lam_j) of the extremal polynomial
    assert np.allclose(lam * pN ** 2, 1 / (2 * N + 1) ** 2)
    for kap in (3., 30., 1e3, 1e5):
        mu, q = 1 / (kap - 1), (sqrt(kap) - 1) / (sqrt(kap) + 1)
        for n in (2 * N, N + 1):
            if n <= N:
                continue
            gap, R2 = kgap(tri(n, 2 - q) / 4 + mu * np.eye(n), e1(n), N)
            if gap > 1e-13:
                assert gap >= mu / 4 * q ** (2 * N) * R2 * (1 - 1e-6)
                if n == N + 1:
                    f = mu / 2 * q ** (2 * N) * ((1 + q) / (1 - q ** (2 * N + 2))) ** 2
                    assert abs(gap / R2 / f - 1) < 1e-2 or gap < 1e-11
    G = np.linalg.cholesky(tri(3) / 4).T                    # as worded: G* applied to a free vector solves in one step
    xs = np.linalg.solve(tri(3) / 4, e1(3))
    assert np.allclose(G.T @ np.linalg.solve(G.T, xs), xs)


@pytest.mark.parametrize("N", [1, 2, 3, 4, 6])
def test_prop1_improved_minimax_instances(N):
    """Dimension N+1, spectrum in [0, s_{N+1}]: exact minimax values attained by Chebyshev nodes. [P1+]"""
    def krylov_value(ev, x2):                     # min over p, deg<=N, p(0)=1 of sum ev p(ev)^2 x2 / 2
        xs = np.sqrt(x2)
        B = np.array(orth([ev ** i * xs for i in range(1, N + 1)], 1e-13)).T
        e = xs - B @ np.linalg.solve(B.T @ (ev[:, None] * B), B.T @ (ev * xs))
        return .5 * np.sum(ev * e ** 2)

    def weights(ev, sgn):                         # stationarity: sum_j W_j sgn_j ev_j^i = 0, i = 1..N
        V = np.array([sgn * (ev / ev.max()) ** i for i in range(1, N + 1)])
        w = np.linalg.svd(V)[2][-1]
        w = w * np.sign(w.sum())
        assert w.min() > 0
        return w
    sg = (-1.) ** np.arange(N + 1)
    lam = np.cos(np.arange(N + 1) * pi / (2 * N + 1)) ** 2
    W = weights(lam, sg / np.sqrt(lam))           # W_j = lam_j x_j^2 , p(lam_j) ~ sg/sqrt(lam)
    x2 = W / lam
    assert abs(krylov_value(lam, x2) / x2.sum() - 1 / (2 * (2 * N + 1) ** 2)) < 1e-8
    for kap in (5., 100., 1e4):
        mu, q = 1 / (kap - 1), (sqrt(kap) - 1) / (sqrt(kap) + 1)
        ev = mu + (1 + np.cos(np.arange(N + 1) * pi / N)) / 2
        W = weights(ev, sg)
        rel = krylov_value(ev, W / ev) / (.5 * W.sum())
        assert abs(rel - 4 / (q ** N + q ** -N) ** 2) < 1e-7
        assert rel >= q ** (2 * N) * (1 - 1e-6)


# ------------------------------------------------------------------------- Proposition 2
def test_prop2_a_b_c_f_g():
    rng = np.random.default_rng(9)
    for tr in range(200):
        P, x1 = rand_problem(rng)
        G, b, mu = P.G, P.b, P.M[0]
        o = run(P, x1, S1=[b])
        assert len(o) <= np.linalg.matrix_rank(G) + 1
        xs, Fs = P.opt()
        its = [np.array(x1)]
        for r in good(o, 1e-5):
            Q = r["Q"]
            z = P.l + (P.u - P.l) * rng.random(len(P.l))
            assert P.m(Q, z) <= P.F(z) + 1e-9 * (1 + abs(P.F(z)))
            co = rng.standard_normal(len(its)); co += (1 - co.sum()) / len(co)
            za = sum(a * i for a, i in zip(co, its))
            assert abs(P.m(Q, za) - P.F(za)) <= 1e-6 * (1 + abs(P.F(za)))
            Pi = np.array(Q).T @ np.array(Q)
            P2 = Prob(Pi @ G, b, mu, P.c, P.l, P.u)          # (b) consistent operator attaining L_t
            assert abs(P2.opt()[1] - r["L"]) <= 1e-8 * (1 + abs(r["L"]))
            its.append(r["x"])
            # (f) inexact primal point
            xt = r["x"] + .05 * rng.random() * (z - r["x"])
            om = (P.m(Q, xt) - r["L"]) / r["g"]
            w = xt - r["xh"]
            Gw = G @ w
            d2 = np.sum(Gw ** 2) - sum((qq @ Gw) ** 2 for qq in Q)
            h = d2 / (mu * w @ w + Gw @ Gw)
            Un = min(P.F(r["xh"] + e * w) for e in (1 - h, 0, 1))
            assert Un - r["L"] <= (h + (1 - h) * om) * r["g"] + 1e-9 * o[0]["g"]
            # (g) inexact adjoint
            y = r["y"]; p = G.T @ y + 1e-2 * rng.standard_normal(G.shape[1]); eta = np.linalg.norm(p - G.T @ y)
            zz = np.clip(-(p + P.c) / mu, P.l, P.u)
            low = -.5 * y @ y - y @ b + P.r(zz) + p @ zz
            assert low - eta * np.linalg.norm(np.maximum(abs(P.l), abs(P.u))) <= Fs + 1e-9 * (1 + abs(Fs))
            assert low - eta * np.linalg.norm(zz) - eta ** 2 / (2 * mu) <= Fs + 1e-9 * (1 + abs(Fs))   # unbounded dom


def test_prop2_d_conjugate_gradients():
    """CG iterates computed as exact Krylov projections (re-orthogonalised basis)."""
    rng = np.random.default_rng(10)
    for tr in range(10):
        n = 8
        G = rng.standard_normal((9, n)) @ np.diag(3. ** -np.arange(n) * 5)
        b, mu = rng.standard_normal(9), .01
        P = Prob(G, b, mu, np.zeros(n), -np.full(n, 1e7), np.full(n, 1e7))
        o = run(P, np.zeros(n))
        M, f, A = G.T @ G + mu * np.eye(n), G.T @ b, np.eye(9) + G @ G.T / mu
        Kp, Kd = [], orth([b])
        for rec in o[:6]:
            Uk = P.F(np.zeros(n))
            if Kp:
                B = np.array(Kp).T
                Uk = P.F(B @ np.linalg.solve(B.T @ M @ B, B.T @ f))
            assert abs(rec["U"] - Uk) <= 1e-9 * P.F(np.zeros(n))        # averaged point = primal CG iterate
            C = np.array(Kd).T
            yd = -C @ np.linalg.solve(C.T @ A @ C, C.T @ b)
            assert abs(P.D(yd) - rec["L"]) <= 1e-9 * P.F(np.zeros(n))   # y_t = dual CG iterate
            Kp = orth(Kp + [M @ Kp[-1] if Kp else f])
            Kd = orth(Kd + [A @ Kd[-1]])


def test_prop2_e_simplex_and_case_B():
    # exact values on the simplex example, G = diag(sigma), b = 0
    s2 = np.arange(1, 30.) ** -2
    for t in range(1, 25):                       # g_{t+1}
        g = 1 / (2 * np.sum(1 / s2[:t + 1]))
        assert g <= 2 * 4 ** (-1 / t) * 2 * exp(np.mean(np.log(s2[:t]))) / t
        gt = 1 / (2 * np.sum(1 / s2[:t]))
        # one step of (B): delta_t^2 = sigma_{t+1}^2
        assert g <= .5 * s2[t] and 1 / g >= 1 / gt + 1 / (2 * s2[t]) - 1e-9
    # (B) with mu = 0 on boxes, high accuracy conic solver
    cp = pytest.importorskip("cvxpy")
    rng = np.random.default_rng(11)
    for tr in range(4):
        n, mm = 5, 6
        G, b, c = rng.standard_normal((mm, n)), rng.standard_normal(mm) * 3, rng.standard_normal(n)
        xh = rng.random(n); a = G @ xh - b; Q = orth([a])
        U = .5 * a @ a + c @ xh; prod = 0.; D2 = float(n)
        prev = None
        for t in range(1, 6):
            x = cp.Variable(n)
            B = np.array(Q)
            pr = cp.Problem(cp.Minimize(.5 * cp.sum_squares(B @ G @ x - B @ b) + c @ x), [x >= 0, x <= 1])
            pr.solve(solver=cp.CLARABEL, tol_gap_abs=1e-11, tol_gap_rel=1e-11, tol_feas=1e-11)
            xt = np.clip(x.value, 0, 1); L = .5 * np.sum((B @ (G @ xt - b)) ** 2) + c @ xt
            g = U - L
            if prev is not None:
                g0, d2 = prev
                assert g <= .5 * d2 + 1e-7 and 1 / max(g, 1e-12) >= 1 / g0 + 1 / (2 * d2) - 1e-3 / g0
                s2 = sig2(G)
                assert g <= 2 * 4 ** (-1 / (t - 1)) * D2 * exp(np.mean(np.log(s2[:t - 1] + 1e-300))) / (t - 1) + 1e-7
            r = G @ xt - b; v = r - B.T @ (B @ r); d2 = v @ v
            if d2 < 1e-10 or g < 1e-6:
                break
            prev = (g, d2)
            w = xt - xh; Gw = G @ w
            e = np.clip(-(a @ Gw + c @ w) / (Gw @ Gw), 0, 1)
            xh, a = xh + e * w, a + e * Gw
            U = min(U, .5 * a @ a + c @ xh); Q = orth(Q + [v])


# ------------------------------------------------------------------------- new: inexact model step, seminorm version
def test_inexact_dual_step():                                                        # Lemma 1-inexact
    rng = np.random.default_rng(12)
    cnt = 0
    for tr in range(200):
        P, x1 = rand_problem(rng)
        o = run(P, x1)
        for r in good(o, 1e-4)[:4]:
            Q = r["Q"]
            y = r["y"] + sum(q * rng.standard_normal() for q in Q) * 10 ** rng.uniform(-3, 0) * r["d"]
            L = P.D(y); x = P.xofy(y); res = P.G @ x - P.b
            pr = sum(q * (q @ res) for q in Q); ep = np.linalg.norm(pr - y)
            v = res - pr; d = np.linalg.norm(v)
            if d < 1e-6 * r["d"]:
                continue
            assert abs(P.m(Q, x) - L - .5 * ep ** 2) <= 1e-8 * (1 + abs(L))
            Q2 = orth(Q + [v]); ip = inv_p(Q2, P.G, P.M); kap = ep / (d * sqrt(ip))
            if kap >= .5:
                continue
            w = x - r["xh"]; Gw = P.G @ w; h = d * d / (P.M[0] * w @ w + Gw @ Gw)
            e = np.clip(-((r["a"] @ Gw) + (P.M * r["xh"]) @ w + P.c @ w) / (P.M[0] * w @ w + Gw @ Gw), 0, 1)
            U2 = P.F(r["xh"] + e * w); L2 = P.m(Q2, P.argmodel(Q2))
            assert U2 - L2 <= theta(h, ip * (1 - 2 * kap)) * (r["U"] - L) + 1e-8 * o[0]["g"]
            cnt += 1
    assert cnt > 100


def test_seminorm_strong_convexity():                                                # Lemma 1-M, Theorem 2-M
    rng = np.random.default_rng(13)
    cnt = 0
    for tr in range(250):
        P, x1 = rand_problem(rng, 6)
        n = len(P.l)
        M = 10 ** rng.uniform(-1.5, .5, n); M[rng.integers(n)] = 0.                 # r is only linear in one coordinate
        P = Prob(P.G, P.b, M, P.c, P.l, P.u)
        try:
            st = good(run(P, x1), 1e-5)
        except np.linalg.LinAlgError:
            continue
        if not st:
            continue
        K = P.G.T @ P.G
        w_, V = np.linalg.eigh(K + np.diag(M)); Bi = V @ np.diag(np.maximum(w_, 1e-14) ** -.5) @ V.T
        lam = np.r_[np.sort(np.clip(np.linalg.eigvalsh(Bi @ K @ Bi), 0, 1))[::-1], np.zeros(40)]
        for r in st:
            assert r["g2"] <= theta(r["h"], r["ip"]) * r["g"] + 1e-7 * st[0]["g"]
            assert r["h"] + r["ip"] <= 1 + 1e-7
            cnt += 1
        N = len(st)
        for k in range(1, N):
            assert st[-1]["g2"] <= max(lam[k], 0) ** (N - k) * st[0]["g"] * (1 + 1e-6) + 1e-7 * st[0]["g"]
    assert cnt > 300
