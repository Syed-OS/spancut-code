"""The Newton solvers and SpanCut must agree on the same discrete problem."""
import os
import sys
import numpy as np
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
pytest.importorskip('dolfinx')
from spancut import core, fem, newton as nw  # noqa: E402


def setup(name, N, nt, mu, tk='smooth', mass='lumped'):
    op, b, mu, l, u = fem.make_problem(name, N, nt, mu, tk, solver='lu', mass=mass)
    r = core.spancut(op, b, mu, l, u, tols=(1e-9,))
    K = nw.KKT(op)

    def gapx(x):
        d = op.G(x) - b
        return (.5 * d @ op.M(d) + .5 * mu * x @ x - r.L) / r.L
    return op, b, mu, l, u, op.cfg['box'], gapx, lambda p: gapx((K.control(p, mu, *op.cfg['box'])[1] * op.sx1).ravel())


@pytest.mark.parametrize('name,mass', [('par_cyl', 'lumped'), ('par_cyl', 'consistent'), ('par_cyl_dg0', 'lumped'), ('par_bdry', 'lumped')])
@pytest.mark.parametrize('inner,nu', [('chol', 1), ('dilu', 1), ('hypre', 1)])
def test_schur_newton(name, mass, inner, nu):
    op, b, mu, l, u, c, gx, gp = setup(name, 16, 16, 1e-3, mass=mass)
    p, rec, st = nw.newton_schur(op, b, mu, *c, inner=inner, nu=nu, eta=.1, ls='exact', tol=1e-9, maxit=40)
    assert abs(gp(p)) < 1e-6


def test_blocks_are_symmetric():
    """the two sweeps are transposes of each other, so the preconditioner is symmetric"""
    op = fem.make_op('par_cyl_var', 12, 8, 'lu')
    rng = np.random.default_rng(0)
    lam = rng.random((op.nt, op.N)) * 1e-2
    for inner, nu in (('sgs', 1), ('dilu', 1), ('dilu', 3), ('chol', 1), ('hypre', 1)):
        B = nw.Blocks(op, inner, nu)
        B.setup(lam)
        x, y = rng.standard_normal((2, op.nt, op.N))
        a, d = np.sum(B.sweep(x, False) * y), np.sum(x * B.sweep(y, True))
        assert abs(a - d) <= 1e-10 * np.linalg.norm(x) * np.linalg.norm(y)


def test_reduced_minres_direct():
    op, b, mu, l, u, c, gx, gp = setup('ell2d_smoothcoef', 24, 1, 1e-4)
    e, rec, st = nw.pdas_reduced(op, b, mu, l, u, eta=.01, maxit=25)
    assert abs(gx(np.clip(-rec[-1]['q'] / mu, l, u))) < 1e-6
    for form in ('schur', 'kkt'):
        p, _, _ = nw.pdas_direct(op, b, mu, *c, form=form, mus=(1e-3,))
        assert abs(gp(p)) < 1e-7
    (y, p), _, _ = nw.newton_minres(op, b, mu, *c, inner='hypre', eta=1e-3, maxit=25)
    assert abs(gp(p)) < 1e-6


def test_final_time_proximal_newton():
    op, b, mu, l, u, c, gx, gp = setup('par_term_var', 16, 16, 1e-3)
    p, rec, st = nw.nested_newton([(op, b, mu, *c)], mus=[1e-1, 1e-2], inner='dilu', nu=2, gam=.1, decay=.5, gmin=1e-2, eta=.1, ls='exact', tol=1e-13, maxit=40)
    assert abs(gp(p)) < 1e-6


@pytest.mark.parametrize('name', ['par3d_cyl_time', 'par_cyl_time', 'par3d_term_time'])
def test_schur_newton_when_the_matrix_depends_on_time(name):
    """the state equation of the KKT object is the one of the operator, and Newton's method finds the minimiser of SpanCut"""
    P = [fem.make_problem(name, N, N, 1e-3, 'smooth', solver='dilu', tol=1e-12) for N in ((6, 12) if '3d' in name else (12, 24))]
    op, b, mu, l, u = P[-1]
    c = op.cfg['box']
    K = nw.KKT(op)
    U = np.random.default_rng(3).random((op.nt, op.nc))
    y = op.forward(op.tau * op.BU(U)).ravel()
    assert np.linalg.norm(K.A(y) - K.BU(U)) < 1e-10 * np.linalg.norm(K.BU(U))
    r = core.spancut(op, b, mu, l, u, tols=(1e-8,))
    F = lambda x: .5 * (op.G(x) - b) @ op.M(op.G(x) - b) + .5 * mu * x @ x
    pr = [(o, bb, m, *c) for o, bb, m, _, _ in P]
    kw = dict(inner='dilu', nu=1, eta=.3, maxit=40) if op.obs == 'all' else dict(inner='dilu', nu=4, gam=.3, decay=.5, gmin=1e-2, eta=.1, maxit=40)
    p, _, _ = nw.nested_newton(pr, mus=[1., 1e-1, 1e-2], tol=1e-9, ctol=1e-3, cit=20, ls='exact', **kw)
    x = (K.control(p, mu, *c)[1] * op.sx1).ravel()
    assert -1e-7 < F(x) / r.U - 1 < 1e-5
