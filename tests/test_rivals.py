"""Every rival reaches the reference value computed by SpanCut, its free bounds enclose it, and the products are counted correctly."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../experiments/finite_differences"))
import numpy as np, pytest
from spancut import spancut, rivals as rv


class Mat:
    def __init__(s, A, w):
        s.A, s.w = A, w; s.m, s.n = A.shape; s.cnt = 0
    def M(s, y): return s.w * y
    def G(s, x): s.cnt += 1; return s.A @ x
    def Gt(s, y): s.cnt += 1; return s.A.T @ (s.w * y)


CASES = [(rv.fista, {}), (rv.fista, dict(strong=False)), (rv.fista, dict(sketch=5)), (rv.fista, dict(sketch=5, krylov=True)), (rv.lbfgs_dual, {}), (rv.lbfgs_dual, dict(h0="bb", scaled=True)),
         (rv.lbfgsb, {}), (rv.ssn, {}), (rv.ssn, dict(recycle=10, eta=.5)), (rv.ssn, dict(mus=(1., .1))), (rv.ssn, dict(warm=6)), (rv.pdas, {}), (rv.mprgp, {}), (rv.mprgp, dict(expansion="cg", power=0)),
         (rv.fcgcg, {}), (rv.fcgcg, dict(keep=8)), (rv.spg, {}), (rv.spg, dict(step="bb2", past=0)), (rv.spg, dict(step="abbmin")),
         (rv.ncg_dual, {}), (rv.ncg_dual, dict(beta="fr")), (rv.ncg_dual, dict(beta="hybrid", scaled=True))]


@pytest.mark.parametrize("fun,kw", CASES)
@pytest.mark.parametrize("seed", [0, 1])
def test_rival(fun, kw, seed):
    g = np.random.default_rng(seed); m, n, mu = 25, 40, 1e-2
    A = np.linalg.qr(g.standard_normal((m, m)))[0] * (1. + np.arange(m)) ** -1 @ np.linalg.qr(g.standard_normal((n, m)))[0].T * 3
    op = Mat(A, 0.5 + g.random(m)); b = A @ g.standard_normal(n) + .1 * g.standard_normal(m); l, u = -.3 * g.random(n), .3 * g.random(n)
    F = spancut(op, b, mu, l, u, tols=(1e-11,)); R = rv.Run(op, b, mu, l, u, F.U, cap=20000, tol=1e-7)
    made = [0]; G, Gt = R.G, R.Gt
    R.G = lambda x: (made.__setitem__(0, made[0] + 1), G(x))[1]; R.Gt = lambda y: (made.__setitem__(0, made[0] + 1), Gt(y))[1]
    with pytest.raises(rv.Done):
        fun(R, **kw)
    assert -1e-10 < R.best <= 1e-7 and R.cnt <= made[0] <= R.cnt + 1
    assert R.L <= F.U * (1 + 1e-10) and R.U >= F.L * (1 - 1e-10)
