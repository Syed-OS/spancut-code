"""Core tests: certificate against an independent QP solver, reference counts, windows, pairs, l1 term, linear term, mass matrix, reuse."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../experiments/finite_differences"))
import numpy as np, pytest
from spancut import spancut, Memory, Box


class Mat:
    def __init__(s, A, W=None):
        s.A, s.W = A, W; s.m, s.n = A.shape; s.cnt = 0
        if W is not None: s.M = lambda y: W @ y
    def G(s, x): s.cnt += 1; return s.A @ x
    def Gt(s, y): s.cnt += 1; return s.A.T @ (y if s.W is None else s.W @ y)


def prob(seed, m=25, n=40, a=1.0, sc=.3):
    g = np.random.default_rng(seed); k = min(m, n)
    A = np.linalg.qr(g.standard_normal((m, k)))[0] * (1 + np.arange(k)) ** -a @ np.linalg.qr(g.standard_normal((n, k)))[0].T * 3
    return Mat(A), A @ g.standard_normal(n) + .1 * g.standard_normal(m), -sc * g.random(n), sc * g.random(n)


def reference(op, b, r):
    import cvxpy as cp
    x = cp.Variable(op.n); R = op.A @ x - b
    q = cp.sum_squares(R) if op.W is None else cp.sum_squares(np.linalg.cholesky(op.W).T @ R)
    f = .5 * q + .5 * r.mu * cp.sum_squares(x) + (r.lin @ x if r.lin is not None else 0) + r.beta * cp.norm1(x)
    p = cp.Problem(cp.Minimize(f), [x >= r.l, x <= r.u]); p.solve(solver="CLARABEL", tol_gap_abs=1e-12, tol_gap_rel=1e-12, tol_feas=1e-12)
    return p.value


OPTS = [dict(), dict(window=1), dict(window=3), dict(window=4, thick=3), dict(enrich="always"), dict(enrich=.2),
        dict(enrich="always", window=1, pairs=3), dict(hull=4)]


@pytest.mark.parametrize("opt", OPTS)
@pytest.mark.parametrize("mu", [1e-1, 1e-3])
def test_bracket(opt, mu):
    op, b, l, u = prob(1); F = reference(op, b, Box(mu, l, u))
    r = spancut(op, b, mu, l, u, tols=(1e-8,), maxsteps=3000, **opt)
    assert r.L <= F + 1e-9 * abs(F) and r.U >= F - 1e-9 * abs(F) and r.gap <= 1.0001e-8 * abs(r.U)
    assert np.all(r.x >= l - 1e-14) and np.all(r.x <= u + 1e-14)
    R = op.A @ r.x - b; assert abs(.5 * R @ R + .5 * mu * r.x @ r.x - r.U) < 1e-10 * abs(r.U)


@pytest.mark.parametrize("beta,lin", [(.02, False), (0., True), (.02, True)])
def test_sparse_and_linear(beta, lin):
    op, b, l, u = prob(3); c = np.random.default_rng(0).standard_normal(op.n) * .05 if lin else None
    r0 = Box(1e-2, l, u, lin=c, beta=beta); F = reference(op, b, r0)
    r = spancut(op, b, None, r=r0, tols=(1e-7,), maxsteps=400)
    assert r.L <= F + 1e-8 * abs(F) and r.U >= F - 1e-8 * abs(F) and r.gap <= 1.01e-7 * abs(r.U)


def test_mass_matrix():
    op, b, l, u = prob(5); g = np.random.default_rng(1); W = np.eye(op.m) + .3 * (lambda B: B @ B.T)(g.standard_normal((op.m, op.m))) / op.m
    op = Mat(op.A, W); F = reference(op, b, Box(1e-2, l, u)); r = spancut(op, b, 1e-2, l, u, tols=(1e-8,))
    assert r.L <= F * (1 + 1e-8) and r.U >= F * (1 - 1e-8) and r.gap <= 1.01e-8 * r.U


def test_reuse_saves():
    op, b, l, u = prob(7, 60, 90); mem = Memory(op); cold = warm = 0; g = np.random.default_rng(2)
    for _ in range(6):
        bb = b + op.A @ g.standard_normal(op.n) * .3
        cold += spancut(op, bb, 1e-3, l, u, tols=(1e-6,)).solves
        r = spancut(op, bb, 1e-3, l, u, tols=(1e-6,), mem=mem); warm += r.solves
        F = reference(op, bb, Box(1e-3, l, u)); assert r.L <= F * (1 + 1e-7) <= r.U * (1 + 3e-7)
    assert warm < .6 * cold


def test_work_independent():
    op, b, l, u = prob(9, 40, 200, sc=.05)
    a, c = (spancut(op, b, 1e-3, l, u, tols=(1e-8,), inner=1e-6, work=w) for w in (1e-6, 1e9)); assert a.solves == c.solves and abs(a.U - c.U) < 1e-9 * a.U


def test_trivial():
    op, b, l, u = prob(11); r = spancut(op, 0 * b, 1e-2, l, u, tols=(1e-6,), relative=False); assert r.gap < 1e-6
    r = spancut(op, b, 1e-2, 0 * l, 0 * u); assert np.all(r.x == 0)


@pytest.mark.parametrize("name,w,ref", [("elliptic 1e-6", 0, [8, 14, 20, 28]), ("terminal 1e-3", 0, [26, 44, 60, 74]), ("cylinder 1e-3", 0, [10, 18, 24, 32]),
                                        ("terminal 1e-3", 10, [34, 64, 98, 132]), ("cylinder 1e-3", 10, [10, 18, 26, 36])])
def test_pilot_counts(name, w, ref):
    from problems import PILOTS
    op, b, mu, l, u = PILOTS[name](); r = spancut(op, b, mu, l, u, tols=(1e-2, 1e-4, 1e-6, 1e-8), window=w)
    assert max(abs(a[1] - c) for a, c in zip(r.marks, ref)) <= 4


@pytest.mark.parametrize("kind", ["random", "zero", "exact Newton"])
@pytest.mark.parametrize("opt", [dict(), dict(window=1, thick=4), dict(window=3)])
def test_additional_directions(kind, opt):
    """bounds for every direction; Corollary `extra`: with full memory the guarantee holds with the number of regular iterations"""
    op, b, l, u = prob(5); mu = 1e-2; F = reference(op, b, Box(mu, l, u)); g = np.random.default_rng(0); m = op.m
    lam = 1 + np.linalg.svd(op.A, compute_uv=False) ** 2 / mu
    d = dict(random=lambda v, x: g.standard_normal(m), zero=lambda v, x: np.zeros(m))
    d["exact Newton"] = lambda v, x: np.linalg.solve(np.eye(m) + (op.A * ((x > l) & (x < u))) @ op.A.T / mu, v)
    r = spancut(op, b, mu, l, u, tols=(1e-8,), maxsteps=3000, direction=d[kind], **opt)
    assert r.L <= F + 1e-9 * F and r.U >= F - 1e-9 * F and r.gap <= 1.0001e-8 * r.U
    R = op.A @ r.x - b
    assert abs(.5 * R @ R + .5 * mu * r.x @ r.x - r.U) <= 1e-9 * F
    if not opt:
        g1 = r.hist[0][2] - r.hist[0][3]
        for t, (_, _, U, L) in enumerate(r.hist[1:], 2):             # gap after iteration t; regular iterations among 1..t-1
            N = t // 2
            bound = min(np.exp(-(N - 2 * k - .5) / (.25 * (1 + np.sqrt(1 + 8 * lam[k])))) for k in range(m))
            assert U - L <= 1.0001 * .5 * b @ b * max(bound, 0) or U - L <= 1.0001 * g1 * bound


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("opt", [dict(), dict(window=1, thick=4), dict(window=3)])
def test_proximal_steps(seed, opt):
    """valid bounds, monotone primal values, and with full memory the guarantee of Corollary `extra` for the number of steps without the proximal term"""
    op, b, l, u = prob(seed); mu = 1e-2; F = reference(op, b, Box(mu, l, u)); m = op.m
    lam = 1 + np.linalg.svd(op.A, compute_uv=False) ** 2 / mu
    r = spancut(op, b, mu, l, u, tols=(1e-8,), maxsteps=3000, prox=True, **opt)
    assert r.L <= F * (1 + 1e-9) and r.U >= F * (1 - 1e-9) and r.gap <= 1.0001e-8 * r.U
    R = op.A @ r.x - b
    assert abs(.5 * R @ R + .5 * mu * r.x @ r.x - r.U) <= 1e-9 * F and np.all((r.x >= l) & (r.x <= u))
    U = np.array([h[2] for h in r.hist]); assert np.all(np.diff(U) <= 0)
    if not opt:
        g1 = r.hist[0][2] - r.hist[0][3]
        for t, (_, _, Ut, Lt) in enumerate(r.hist[1:], 2):
            N = t // 2                                                # iterations 1, 3, ... without the proximal term among 1..t-1
            bound = min(np.exp(-(N - 2 * k - .5) / (.25 * (1 + np.sqrt(1 + 8 * lam[k])))) for k in range(m))
            assert Ut - Lt <= 1.0001 * max(g1, .5 * b @ b) * bound


def test_damped_model_step():
    """the model step with the proximal term minimizes 1/2|Pi_S(Gx-b)|^2 + r(x) + eta/2|x-z|^2, also with a linear and an l1 term"""
    op, b, l, u = prob(3); g = np.random.default_rng(1); lin = .1 * g.standard_normal(op.n)
    mem = Memory(op)
    for _ in range(5):
        mem.add(g.standard_normal(op.m))
    r = Box(.05, l, u, lin, .02); eta = .3; z = np.clip(g.standard_normal(op.n), l, u)
    from spancut.core import Model
    c, x, _, grad = Model(mem, r.damped(eta, z)).solve(mem.coef(b), np.zeros(5), 1e-12, 1e9)
    f = lambda x: .5 * np.sum((mem.P[:5] @ x - mem.coef(b)) ** 2) + r(x) + .5 * eta * (x - z) @ (x - z)
    assert np.linalg.norm(grad) <= 1e-11
    assert all(f(x) <= f(np.clip(x + h * g.standard_normal(op.n), l, u)) + 1e-13 for h in np.repeat([1e-4, 1e-2, 1], 200))


@pytest.mark.parametrize("seed", range(5))
def test_proximal_step_estimate(seed):
    """Proposition `proxstep`: F(x) <= m_t(x) + e_t^2/2 |x-xh|^2, and the proximal step with eta >= e_t^2 reduces the error by eta/(mu+eta)"""
    from spancut.core import Model
    op, b, l, u = prob(seed); mu = .02; g = np.random.default_rng(seed); r = Box(mu, l, u); F = lambda x: .5 * np.sum((op.A @ x - b) ** 2) + r(x)
    Fs = reference(op, b, r); mem = Memory(op); xh = np.clip(g.standard_normal(op.n), l, u); mem.add(op.A @ xh - b)
    for _ in range(6):
        k = mem.k; V = mem.V[:k]; E = op.A - V.T @ (V @ op.A); e2 = np.linalg.norm(E, 2) ** 2
        m = lambda x: .5 * np.sum((V @ (op.A @ x - b)) ** 2) + r(x)
        for x in np.clip(g.standard_normal((20, op.n)), l, u):
            assert m(x) - 1e-12 <= F(x) <= m(x) + .5 * e2 * np.sum((x - xh) ** 2) + 1e-12
        for eta in (e2, 3 * e2):
            x = Model(mem, r.damped(eta, xh)).solve(mem.coef(b), np.zeros(k), 1e-12, 1e9)[1]
            assert F(x) - Fs <= eta / (mu + eta) * (F(xh) - Fs) + 1e-9 * Fs
        xh = xh + .5 * (x - xh); mem.add(op.A @ xh - b); mem.add(g.standard_normal(op.m))


def test_newton_directions_help():
    op, b, l, u = prob(6); mu = 1e-4; m = op.m
    d = lambda v, x: np.linalg.solve(np.eye(m) + (op.A * ((x > l) & (x < u))) @ op.A.T / mu, v)
    a, c = (spancut(op, b, mu, l, u, tols=(1e-8,), direction=q) for q in (None, d))
    assert c.steps <= a.steps


def test_first_model_step_with_a_huge_outlier():
    """At c = 0 all variables are at a bound, the Newton matrix is the identity and the step is too long by many orders of magnitude; the line search must not give up."""
    g = np.random.default_rng(3); m, n = 40, 90
    s = np.r_[1e6 * np.ones(3), np.linspace(1, .3, m - 3)]
    A = np.linalg.qr(g.standard_normal((m, m)))[0] * s @ np.linalg.qr(g.standard_normal((n, m)))[0].T
    b = A @ np.full(n, .6) + 1e-2 * g.standard_normal(m); its = []
    for scale in (1e-6, 1.):                                        # outliers of size 1 and 1e6
        B = A + (scale - 1) * (A @ np.linalg.svd(A)[2][:3].T) @ np.linalg.svd(A)[2][:3]; d = B @ np.full(n, .6) + (b - A @ np.full(n, .6))
        op = type("Op", (), dict(m=m, n=n, cnt=0))(); op.G = lambda x, B=B: B @ x; op.Gt = lambda y, B=B: B.T @ y
        r = spancut(op, d, 1e-5, np.zeros(n), np.ones(n), tols=(1e-6,), maxsteps=300)
        assert r.gap <= 1e-6 * r.U and r.U < 10 * (.5 * np.sum((B @ np.full(n, .6) - d) ** 2) + .5e-5 * .36 * n); its.append(r.steps)
    assert its[1] <= its[0] + 6


def test_inexact_step_without_new_direction():
    """min 1/2 (x1 + x2 - 3)^2 + 1/2 |x|^2 with x1 <= 0.992: S is the whole space after the first step, and with the default accuracy of the
    model step the gap is still 2e-5; the solver has to solve the model step more accurately instead of stopping."""
    A = np.array([[1., 1.]])
    for prox in (False, True):
        r = spancut(Mat(A), np.array([3.]), 1., np.array([-2., -2.]), np.array([.992, 2.]), tols=(1e-6,), prox=prox)
        assert r.converged and r.gap <= 1e-6 * r.U and np.allclose(r.x, [.992, 1.004], atol=2e-3)
    r = spancut(Mat(np.diag(np.arange(1., 9.))), np.ones(8), 1e-3, np.full(8, -9.), np.full(8, 9.), tols=(1e-10,), maxsteps=2)
    assert not r.converged and r.gap > 1e-10 * r.U


def test_first_step_without_new_direction_and_negative_values():
    q = 2 ** -.5; e = .008; A = np.array([[q, 1, 0], [q, 0, 1.]])      # the first step adds nothing to S; numeric `enrich` is initialized later
    r = spancut(Mat(A), np.full(2, 3 * q), 1., np.full(3, -5.), np.array([1 - e, (1 + e / 4) * q, 5.]), tols=(1e-10,), enrich=.5)
    assert r.converged
    A = np.array([[.5, 0, -.5, 1, 0, 1]]); l = np.array([-.6, -1.7, -.9, -1.3, -.7, -.6]); u = np.array([.9, 1.9, .8, .6, .2, 1.1])
    box = Box(.01, l, u, np.array([.9, 1.2, -.6, 1.5, .2, -.1]), 0.)   # linear term: F < 0 at x0
    r = spancut(Mat(A), np.array([2.1]), .01, r=box, tols=(1e-6,), x0=np.array([-.6, -1.2, -.8, -1.3, .2, .7]), maxsteps=150)
    assert r.U < 0 and r.L <= r.U and r.gap <= 1e-6 * abs(r.U)
