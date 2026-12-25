import os
import sys
import numpy as np
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
pytest.importorskip('dolfinx')
from spancut import fem  # noqa: E402

CASES = [(k, 12 if v['dim'] == 2 else 6) for k, v in fem.PROBLEMS.items() if not v.get('coef_t')]          # time-dependent matrices: tests at the end


@pytest.mark.parametrize('mass', ['lumped', 'consistent'])
@pytest.mark.parametrize('name,N', CASES)
def test_adjoint_direct(name, N, mass):
    op = fem.make_op(name, N, 7, 'lu', mass=mass)
    r = np.random.default_rng(1)
    for _ in range(3):
        x, y = r.standard_normal(op.n), r.standard_normal(op.m)
        gx, gy = op.G(x), op.Gt(y)
        My = op.M(y)
        a, b = gx @ My, x @ gy
        assert abs(a - b) <= 1e-12 * np.sqrt((gx @ op.M(gx)) * (y @ My))
    assert op.cnt == 6
    Y = r.standard_normal((op.m, 3))
    assert np.allclose(op.M(Y)[:, 1], op.M(Y[:, 1]), rtol=1e-14)


@pytest.mark.parametrize('name', ['ell2d_smoothcoef', 'ell3d', 'par_cyl_var', 'par_term', 'par_adv', 'par_bdry'])
def test_adjoint_and_agreement_amg(name):
    N = 16 if fem.PROBLEMS[name]['dim'] == 2 else 8
    a = fem.make_op(name, N, 8, 'amg', tol=1e-13)
    d = fem.make_op(name, N, 8, 'lu')
    r = np.random.default_rng(2)
    x, y = r.standard_normal(a.n), r.standard_normal(a.m)
    gx, gy = a.G(x), a.Gt(y)
    assert abs(gx @ a.M(y) - x @ gy) <= 1e-11 * np.sqrt((gx @ a.M(gx)) * (y @ a.M(y)))
    assert np.linalg.norm(gx - d.G(x)) <= 1e-10 * np.linalg.norm(gx)
    assert np.linalg.norm(gy - d.Gt(y)) <= 1e-10 * np.linalg.norm(gy)
    assert a.cycles > 0


def test_control_scaling():
    """x.x equals the squared L2 norm of the control u = 1 on (0,1)^2 x (0,1)"""
    op = fem.make_op('par_cyl_dg0', 8, 5, 'lu')
    x = np.ones(op.n) * op.sx
    assert abs(x @ x - 1) < 1e-12


def test_elliptic_convergence():
    e = []
    for N in (8, 16, 32):
        op = fem.make_op('ell2d', N, solver='lu', mass='consistent')
        X = op.geo['X']
        ue = np.sin(np.pi * X[:, 0]) * np.sin(np.pi * X[:, 1])
        d = op.G(2 * np.pi ** 2 * ue * op.sx) - ue
        e.append(np.sqrt(d @ op.M(d)))
    assert e[0] / e[1] > 3.3 and e[1] / e[2] > 3.6


def test_parabolic_convergence():
    e = []
    for N, nt in ((8, 8), (16, 32), (32, 128)):
        op = fem.make_op('par_cyl', N, nt, 'lu', mass='consistent')
        X = op.geo['X']
        q = np.sin(np.pi * X[:, 0]) * np.sin(np.pi * X[:, 1])
        T = np.arange(1, nt + 1) / nt
        u = np.outer(np.cos(T) + .02 * 2 * np.pi ** 2 * np.sin(T), q)
        d = op.G(u.ravel() * op.sx) - np.outer(np.sin(T), q).ravel()
        e.append(np.sqrt(d @ op.M(d)))
    assert e[0] / e[1] > 3 and e[1] / e[2] > 3.4


def test_mesh_independent_norm():
    s = []
    for N in (16, 32, 48):
        op = fem.make_op('par_cyl_var', N, 16, 'lu')
        x = np.random.default_rng(0).random(op.n)
        for _ in range(15):
            y = op.Gt(op.G(x))
            lam = np.linalg.norm(y) / np.linalg.norm(x)
            x = y
        s.append(lam)
    assert abs(s[1] / s[2] - 1) < .02


@pytest.mark.parametrize('name', ['par_cyl_var', 'par_term_var', 'par3d_term', 'par_partial'])
def test_compiled_steps_agree_with_factorisation(name):
    pytest.importorskip('numba')
    a, d = fem.make_op(name, 8, 9, 'dilu', tol=1e-13), fem.make_op(name, 8, 9, 'lu')
    g = np.random.default_rng(1)
    x, y = g.random(a.n), g.random(a.m)
    assert np.linalg.norm(a.G(x) - d.G(x)) < 1e-10 * np.linalg.norm(d.G(x))
    assert np.linalg.norm(a.Gt(y) - d.Gt(y)) < 1e-10 * np.linalg.norm(d.Gt(y))


@pytest.mark.parametrize('name', ['par_cyl_time', 'par_term_time', 'par3d_cyl_time', 'par3d_term_time'])
def test_diffusion_that_depends_on_time(name):
    """against a dense solution of all time steps at once; adjoint identity"""
    pytest.importorskip('numba')
    N, nt = 6, 5
    op = fem.make_op(name, N, nt, 'dilu', tol=1e-13)
    K, Ks = [fem.assemble(op.cfg['dim'], N, c)['K'].toarray() for c in ('const', 'smooth')]
    g = np.random.default_rng(2)
    x, y = g.random(op.n), g.random(op.m)
    F = op.tau * op.BU(x.reshape(nt, op.nc) / op.sx1)
    z, Y = np.zeros(op.N), []
    for k in range(nt):
        A = np.diag(op.geo['ml']) + op.tau * op.kap * (K + np.cos(2 * np.pi * (k + 1) / nt) * (Ks - K))
        z = np.linalg.solve(A, F[k] + op.geo['ml'] * z)
        Y.append(z)
    Y = np.array(Y) if op.obs == 'all' else Y[-1]
    assert np.linalg.norm(op.G(x) - Y.ravel()) < 1e-10 * np.linalg.norm(Y)
    assert abs(op.G(x) @ op.M(y) - x @ op.Gt(y)) < 1e-11 * np.linalg.norm(x) * np.linalg.norm(op.Gt(y))
