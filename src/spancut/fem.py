"""Finite element control-to-observation operators.

Discretisation.  P1 states on simplicial meshes (assembled with dolfinx, then scipy CSR), implicit Euler in time.  Controls
live in a space with a DIAGONAL mass matrix D: 'P1L' (P1 nodal values with the lumped mass matrix), 'DG0' (cellwise constant)
or 'BDRY' (nodal values on part of the boundary, lumped boundary mass matrix, entering as Neumann data).  Box constraints are
therefore separable.  One time step reads

    A y_k = E y_{k-1} + tau B u_k ,      A = E + tau K  (parabolic),    A = K, E = 0, tau = nt = 1  (elliptic).

The control vector handed to the algorithms is x = (tau D)^{1/2} u, so x.x is the L2(0,T;L2) inner product of the control.

Interface of an operator `op`
    n, m            control dimension, observation dimension
    G(x)            coefficients of the observed state (zero initial and boundary data)
    M(y)            observation mass matrix times y; y has shape (m,) or (m,k)
    Gt(y)           Hilbert space adjoint:  G(x).M(y) == x.Gt(y)
    cnt, t, cycles  PDE solves (one forward or one adjoint sweep = 1), seconds spent in them, preconditioner applications
    tol             relative residual tolerance of the iterative linear solver
"""
import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

# ---------------------------------------------------------------- assembly


def _csr(M):
    M.scatter_reverse()
    A = M.to_scipy().tocsr()
    A.sort_indices()
    return A


def coefficient(name, x, dim):
    """scalar diffusion coefficient, UFL expression"""
    import ufl
    if name == 'const':
        return 1.0
    if name == 'smooth':
        e = 1 + 0.9 * ufl.sin(2 * ufl.pi * x[0]) * ufl.sin(2 * ufl.pi * x[1])
        return e
    if name == 'jump':      # contrast 100 in a disc
        r2 = sum((x[i] - 0.3) ** 2 for i in range(dim))
        return ufl.conditional(ufl.lt(r2, 0.04), 10.0, 0.1)
    raise ValueError(name)


_cache = {}


def assemble(dim, N, coef='const', bc='dirichlet', adv=0.0, control='P1L', obs_box=None, reaction=0.0):
    """Matrices on the free dofs of an N^dim simplicial mesh of the unit cube.  bc: 'dirichlet' (all of the boundary) or
    'mixed' (Dirichlet at x0=0, Neumann elsewhere)."""
    key = (dim, N, coef, bc, adv, control, obs_box, reaction)
    if key in _cache:
        return _cache[key]
    import ufl
    from mpi4py import MPI
    from dolfinx import mesh, fem
    if dim == 2:
        dom = mesh.create_unit_square(MPI.COMM_SELF, N, N)
    else:
        dom = mesh.create_unit_cube(MPI.COMM_SELF, N, N, N)
    V = fem.functionspace(dom, ('Lagrange', 1))
    u, v = ufl.TrialFunction(V), ufl.TestFunction(V)
    x = ufl.SpatialCoordinate(dom)
    c = coefficient(coef, x, dim)
    a = c * ufl.inner(ufl.grad(u), ufl.grad(v)) * ufl.dx
    if adv:
        w = ufl.as_vector([adv * (x[1] - 0.5), -adv * (x[0] - 0.5)] + [0.0] * (dim - 2))
        a = a + ufl.dot(w, ufl.grad(u)) * v * ufl.dx
    if reaction:
        a = a + reaction * u * v * ufl.dx
    mat = lambda f: _csr(fem.assemble_matrix(fem.form(f)))
    K = mat(a)
    M = mat(u * v * ufl.dx)
    X = V.tabulate_dof_coordinates()[:, :dim]
    eps = 1e-10
    if bc == 'dirichlet':
        free = np.all((X > eps) & (X < 1 - eps), axis=1)
    else:
        free = X[:, 0] > eps
    fr = np.flatnonzero(free)
    out = dict(dim=dim, N=N, X=X[fr], K=K[fr][:, fr].tocsr(), M=M[fr][:, fr].tocsr(), ml=np.asarray(M.sum(1)).ravel()[fr])
    # lumped = row sums over ALL dofs (exact integral of the hat function)
    if control == 'P1L':
        out['B'] = sp.diags(out['ml']).tocsr()
        out['D'] = out['ml'].copy()
        out['Xc'] = out['X']
    elif control == 'DG0':
        W = fem.functionspace(dom, ('DG', 0))
        uu = ufl.TrialFunction(W)
        B = mat(uu * v * ufl.dx)
        out['B'] = B[fr].tocsr()
        out['D'] = np.asarray(B.sum(0)).ravel()
        out['Xc'] = W.tabulate_dof_coordinates()[:, :dim]
    elif control == 'BDRY':
        Mb = mat(u * v * ufl.ds)
        mb = np.asarray(Mb.sum(1)).ravel()
        j = np.flatnonzero(free & (mb > 0))
        inv = -np.ones(X.shape[0], int)
        inv[fr] = np.arange(len(fr))
        out['B'] = sp.csr_matrix((mb[j], (inv[j], np.arange(len(j)))), shape=(len(fr), len(j)))
        out['D'] = mb[j]
        out['Xc'] = X[j]
    if obs_box is None:
        out['io'] = None
        out['Mo'] = out['M']
        out['mol'] = out['ml']
    else:
        lo, hi = obs_box
        ind = 1.0
        for i in range(dim):
            ind = ind * ufl.conditional(ufl.And(ufl.gt(x[i], lo), ufl.lt(x[i], hi)), 1.0, 0.0)
        Mo = mat(ind * u * v * ufl.dx)[fr][:, fr].tocsr()
        ml = np.asarray(Mo.sum(1)).ravel()
        io = np.flatnonzero(ml > 0)
        out['io'] = io
        out['Mo'] = Mo[io][:, io].tocsr()
        out['mol'] = ml[io]
    for k in ('K', 'M', 'Mo', 'B'):
        out[k].eliminate_zeros()
        out[k].sort_indices()
    _cache[key] = out
    return out


# ---------------------------------------------------------------- linear solvers with one setup


class Direct:
    """sparse Cholesky (CHOLMOD) for symmetric matrices, SuperLU otherwise"""

    def __init__(s, A, sym=True):
        s.cycles = 0
        s.sym = sym
        s.f = None
        if sym:
            try:
                from sksparse.cholmod import cho_factor
                s.f = cho_factor(A.tocsc())
                s.kind = 'cholmod'
            except Exception:
                s.f = None
        if s.f is None:
            s.f = spl.splu(A.tocsc())
            s.kind = 'splu'

    def solve(s, b, trans=False, x0=None, tol=None):
        if s.kind == 'cholmod':
            return s.f.solve(b)
        return s.f.solve(b, 'T' if trans else 'N')


class Krylov:
    """PETSc CG (GMRES if nonsymmetric) with a library preconditioner: 'hypre', 'gamg', 'icc', 'jacobi', 'sor'.
    cycles counts applications of the preconditioner."""

    def __init__(s, A, pc='hypre', tol=1e-10, sym=True, strong=None):
        from petsc4py import PETSc
        s.P = PETSc
        s.tol = tol
        s.cycles = 0
        s.sym = sym
        s.pcname = pc
        s.k = s._mk(A, pc, strong)
        s.kt = None if sym else s._mk(A.T.tocsr(), pc, strong)
        s.b = s.k.getOperators()[0].createVecRight()
        s.x = s.b.duplicate()

    def _mk(s, A, pc, strong):
        P = s.P
        A = A.tocsr()
        A.sort_indices()
        mat = P.Mat().createAIJ(A.shape, csr=(A.indptr.astype(P.IntType), A.indices.astype(P.IntType), A.data), comm=P.COMM_SELF)
        k = P.KSP().create(P.COMM_SELF)
        k.setOperators(mat)
        k.setType('cg' if s.sym else 'gmres')
        k.setNormType(P.KSP.NormType.UNPRECONDITIONED)
        if not s.sym:
            k.setPCSide(P.PC.Side.RIGHT)
        setup_pc(k.getPC(), pc, strong)
        k.setTolerances(rtol=s.tol, atol=1e-300, max_it=500)
        k.setUp()
        return k

    def solve(s, b, trans=False, x0=None, tol=None):
        k = s.kt if (trans and not s.sym) else s.k
        k.setTolerances(rtol=s.tol if tol is None else tol)
        s.b.array[:] = b
        if x0 is None:
            k.setInitialGuessNonzero(False)
        else:
            s.x.array[:] = x0
            k.setInitialGuessNonzero(True)
        k.solve(s.b, s.x)
        if k.getConvergedReason() < 0:
            raise RuntimeError('linear solver failed: %d' % k.getConvergedReason())
        s.cycles += k.getIterationNumber()
        return s.x.array.copy()


def setup_pc(pc, name, strong=None):
    from petsc4py import PETSc
    if name == 'hypre':
        pc.setType('hypre')
        pc.setHYPREType('boomeramg')
        o = PETSc.Options()
        pre = 'ba%d_' % id(pc)
        pc.setOptionsPrefix(pre)
        o[pre + 'pc_hypre_boomeramg_relax_type_all'] = 'symmetric-SOR/Jacobi'
        if strong is not None:
            o[pre + 'pc_hypre_boomeramg_strong_threshold'] = strong
        pc.setFromOptions()
    elif name == 'sor':
        pc.setType('sor')
        pre = 'so%d_' % id(pc)
        pc.setOptionsPrefix(pre)
        PETSc.Options()[pre + 'pc_sor_symmetric'] = None
        pc.setFromOptions()
    else:
        pc.setType(name)


# ---------------------------------------------------------------- the operator


class ControlOp:
    def __init__(s, geo, nt=1, tau=1.0, kap=1.0, obs='all', solver='amg', tol=1e-10, mass='lumped', sym=True, guess=True, K2=None):
        """nt=1, tau=1 with parabolic=False gives the elliptic problem; obs: 'all' (whole cylinder) or 'final'.
        mass: 'lumped' or 'consistent' for the time derivative and the tracking norm.
        K2: the diffusion matrix of the time step that ends at t is K + cos(2 pi t) K2 (solver 'dilu' only); A is then the matrix with
        K2 = 0, and data[k] are the entries of the matrix of step k on the pattern of A."""
        s.geo, s.nt, s.tau, s.kap, s.obs, s.mass, s.sym, s.guess = geo, nt, tau, kap, obs, mass, sym, guess
        s.parabolic = nt > 1
        s.N = geo['K'].shape[0]
        s.B, s.D = geo['B'], geo['D']
        s.nc = len(s.D)
        lum = mass == 'lumped'
        s.E = (sp.diags(geo['ml']).tocsr() if lum else geo['M']) if s.parabolic else None
        s.A = ((s.E + (tau * kap) * geo['K']) if s.parabolic else kap * geo['K']).tocsr()
        s.A.sort_indices()
        s.data = None
        if K2 is not None:
            Z = abs(geo['K']) + abs(K2)
            Z.data[Z.data < 1e-13 * Z.data.max()] = 0
            Z.eliminate_zeros()
            Z.sort_indices()
            row = np.repeat(np.arange(s.N), np.diff(Z.indptr))
            on = lambda M: np.asarray(M.tocsr()[row, Z.indices]).ravel()
            a0, a2 = on(s.A), tau * kap * on(K2)
            s.data = a0 + np.cos(2 * np.pi * np.arange(1, nt + 1) / nt)[:, None] * a2
            s.A = sp.csr_matrix((a0, Z.indices, Z.indptr), shape=Z.shape)
        s.io = geo['io']
        s.Mo = sp.diags(geo['mol']).tocsr() if lum else geo['Mo']
        s.mo_diag = geo['mol'] if lum else None
        s.mo = s.Mo.shape[0]
        s.nobs = nt if obs == 'all' else 1
        s.n = nt * s.nc
        s.m = s.nobs * s.mo
        s.w = tau if obs == 'all' else 1.0
        s.sx1 = np.sqrt(tau * s.D)
        s.sx = np.tile(s.sx1, nt)
        s.Bdiag = s.B.data if (s.B.shape[0] == s.B.shape[1] and s.B.nnz == s.N) else None
        s.Bt = s.B.T.tocsr()
        s.At = None if sym else s.A.T.tocsr()
        s.ediag = geo['ml'] if (lum and s.parabolic) else None
        s.wM = np.tile(s.w * s.mo_diag, s.nobs) if lum else sp.kron(sp.eye(s.nobs), s.w * s.Mo).tocsr()
        s.solver = solver
        t = time.perf_counter()
        if solver == 'dilu':
            if not (sym and lum and s.parabolic):
                raise NotImplementedError("solver 'dilu': symmetric parabolic problems with lumped mass matrix")
            from .newton import _pattern
            from .timestep import Steps
            s.S = Steps(*_pattern(s), geo['ml'], nt, tol)
        elif K2 is not None:
            raise NotImplementedError("matrices that depend on time: solver 'dilu' only")
        else:
            s.S = Direct(s.A, sym) if solver == 'lu' else Krylov(s.A, {'amg': 'hypre'}.get(solver, solver), tol, sym)
        s.t_setup = time.perf_counter() - t
        s.cnt, s.t, s.nsolve = 0, 0.0, 0

    # settings and counters -------------------------------------------------
    @property
    def tol(s):
        return getattr(s.S, 'tol', 0.0)

    @tol.setter
    def tol(s, v):
        if hasattr(s.S, 'tol'):
            s.S.tol = v

    @property
    def cycles(s):
        return s.S.cycles

    def reset(s):
        s.cnt, s.t, s.S.cycles = 0, 0.0, 0

    # building blocks -------------------------------------------------------
    def BU(s, U):
        """rows of U are controls; returns rows B u"""
        return U * s.Bdiag if s.Bdiag is not None else (s.B @ U.T).T

    def BtP(s, P):
        return P * s.Bdiag if s.Bdiag is not None else (s.Bt @ P.T).T

    def Ev(s, y, trans=False):
        return s.ediag * y if s.ediag is not None else s.E @ y

    def forward(s, F):
        """solve with rows of F as right-hand sides; returns all states"""
        if s.solver == 'dilu':
            return s.S.sweep(F, False)
        Y = np.empty((s.nt, s.N))
        y = yo = None
        for k in range(s.nt):
            f = F[k] if y is None else F[k] + s.Ev(y)
            g = None if (y is None or not s.guess) else (y if yo is None else 2 * y - yo)
            yn = s.S.solve(f, False, g)
            yo, y = y, yn
            Y[k] = y
        return Y

    def adjoint(s, R):
        """R: rows are right-hand sides, or a single vector for the final time only"""
        if s.solver == 'dilu':
            return s.S.sweep(R, True)
        P = np.empty((s.nt, s.N))
        p = po = None
        for k in range(s.nt - 1, -1, -1):
            r = R[k] if R.ndim == 2 else (R if k == s.nt - 1 else None)
            f = r if p is None else (s.Ev(p) if r is None else r + s.Ev(p))
            g = None if (p is None or not s.guess) else (p if po is None else 2 * p - po)
            pn = s.S.solve(f, True, g)
            po, p = p, pn
            P[k] = p
        return P

    # the interface ---------------------------------------------------------
    def G(s, x):
        a = time.perf_counter()
        U = x.reshape(s.nt, s.nc) / s.sx1
        Y = s.forward(s.tau * s.BU(U))
        if s.obs == 'final':
            Y = Y[-1:]
        r = (Y if s.io is None else Y[:, s.io]).reshape(-1)
        s.cnt += 1
        s.t += time.perf_counter() - a
        return r

    def Gt(s, y):
        a = time.perf_counter()
        R = s.M(y).reshape(s.nobs, s.mo)
        if s.io is not None:
            Z = np.zeros((s.nobs, s.N))
            Z[:, s.io] = R
            R = Z
        P = s.adjoint(R if s.obs == 'all' else R[0])
        g = (s.BtP(P) * (s.tau / s.sx1)).reshape(-1)
        s.cnt += 1
        s.t += time.perf_counter() - a
        return g

    def M(s, y):
        if s.mo_diag is not None:
            return s.wM * y if y.ndim == 1 else s.wM[:, None] * y
        return s.wM @ y


# ---------------------------------------------------------------- named problems


def target(kind, X, T, scale=1.0):
    """rows = times; smooth or discontinuous target"""
    c = X.shape[1]
    if kind == 'smooth':
        q = np.ones(len(X))
        for i in range(c):
            q = q * np.sin(np.pi * X[:, i])
        t = np.ones(1) if T is None else 1 + np.sin(4 * T)
        return scale * .25 * np.outer(t, q)
    ctr = (.5, .4, .5)[:c]
    q = 1. * (sum((X[:, i] - ctr[i]) ** 2 for i in range(c)) < .06) + .5 * (X[:, 0] > .6)
    t = np.ones(1) if T is None else 1. * (T > .3)
    return scale * .3 * np.outer(t, q)


def target_elliptic(kind, X):
    """two elliptic targets (unreachable within |u| <= 2)"""
    x, y = X[:, 0], X[:, 1]
    if kind == 'smooth':
        return np.sin(2 * np.pi * x) * np.sin(2 * np.pi * y) * np.exp(2 * x) / 60
    return .02 * ((x - .5) ** 2 + (y - .4) ** 2 < .06) - .01 * ((abs(x - .7) < .1) & (y > .5))


PROBLEMS = {
    # name: dim, parabolic, options.  scale = amplitude factor of the target (scale_rough for the discontinuous one), box = bounds on the control
    'ell2d': dict(dim=2, par=False, kap=1.0, scale=4.0, scale_rough=1.0, box=(0., 15.)),
    'ell2d_smoothcoef': dict(dim=2, par=False, kap=1.0, coef='smooth', scale=4.0, scale_rough=1.0, box=(0., 15.)),
    'ell2d_jump': dict(dim=2, par=False, kap=1.0, coef='jump', scale=4.0, scale_rough=1.0, box=(0., 15.)),
    'ell2d_pilot': dict(dim=2, par=False, kap=1.0, box=(-2., 2.), scale=1.0, target='elliptic'),
    'ell2d_dg0': dict(dim=2, par=False, kap=1.0, control='DG0', coef='smooth', scale=4.0, scale_rough=1.0, box=(0., 15.)),
    'ell3d': dict(dim=3, par=False, kap=1.0, scale=4.0, scale_rough=1.0, box=(0., 20.)),
    'ell3d_smoothcoef': dict(dim=3, par=False, kap=1.0, coef='smooth', scale=4.0, scale_rough=1.0, box=(0., 20.)),
    'ell2d_partial': dict(dim=2, par=False, kap=1.0, coef='smooth', scale=4.0, scale_rough=1.0, box=(0., 15.), obs_box=(.25, .75)),
    'par_cyl': dict(dim=2, par=True, kap=.02, obs='all', scale=1.0, box=(0., 1.5)),
    'par_cyl_var': dict(dim=2, par=True, kap=.02, coef='smooth', obs='all', scale=1.0, box=(0., 1.5)),
    'par_cyl_unit': dict(dim=2, par=True, kap=1.0, obs='all', scale=1.0, box=(0., 6.)),
    'par_cyl_dg0': dict(dim=2, par=True, kap=.02, control='DG0', obs='all', scale=1.0, box=(0., 1.5)),
    'par_term': dict(dim=2, par=True, kap=.02, obs='final', scale=1.0, box=(0., .3)),
    'par_term_var': dict(dim=2, par=True, kap=.02, coef='smooth', obs='final', scale=1.0, box=(0., .3)),
    'par_partial': dict(dim=2, par=True, kap=.02, coef='smooth', obs='all', scale=1.0, box=(0., 1.5), obs_box=(.25, .75)),
    'par_adv': dict(dim=2, par=True, kap=.02, obs='all', scale=1.0, box=(0., 1.5), adv=50.0),
    'par_bdry': dict(dim=2, par=True, kap=.1, obs='all', scale=1.0, box=(-.5, .5), bc='mixed', control='BDRY'),
    'par_bdry_term': dict(dim=2, par=True, kap=.1, obs='final', scale=1.0, box=(-.5, .5), bc='mixed', control='BDRY'),
    'par3d_cyl': dict(dim=3, par=True, kap=.02, obs='all', scale=1.0, box=(0., 1.5)),
    'par3d_cyl_unit': dict(dim=3, par=True, kap=1.0, obs='all', scale=1.0, box=(0., 9.)),
    'par3d_term': dict(dim=3, par=True, kap=.02, obs='final', scale=1.0, box=(0., .3)),
    # diffusion .02 (1 + .9 sin(2 pi x) sin(2 pi y) cos(2 pi t)): every time step has its own matrix
    'par_cyl_time': dict(dim=2, par=True, kap=.02, coef_t='smooth', obs='all', scale=1.0, box=(0., 1.5)),
    'par_term_time': dict(dim=2, par=True, kap=.02, coef_t='smooth', obs='final', scale=1.0, box=(0., .3)),
    'par3d_cyl_time': dict(dim=3, par=True, kap=.02, coef_t='smooth', obs='all', scale=1.0, box=(0., 1.5)),
    'par3d_term_time': dict(dim=3, par=True, kap=.02, coef_t='smooth', obs='final', scale=1.0, box=(0., .3)),
}


def make_op(name, N, nt=None, solver='amg', tol=1e-10, mass='lumped', **over):
    c = dict(PROBLEMS[name], **over)
    adv = c.get('adv', 0.0)
    geo = assemble(c['dim'], N, c.get('coef', 'const'), c.get('bc', 'dirichlet'), adv, c.get('control', 'P1L'), c.get('obs_box'))
    nt = (nt or N) if c['par'] else 1
    K2 = None
    if c.get('coef_t'):                                               # part of the diffusion that is multiplied by cos(2 pi t)
        K2 = assemble(c['dim'], N, c['coef_t'], c.get('bc', 'dirichlet'), adv, c.get('control', 'P1L'), c.get('obs_box'))['K'] - geo['K']
    op = ControlOp(geo, nt, 1. / nt, c['kap'], c.get('obs', 'all'), solver, tol, mass, sym=not adv, K2=K2)
    op.name, op.cfg = name, c
    return op


def make_problem(name, N, nt=None, mu=1e-5, target_kind='smooth', noise=0.0, seed=0, solver='amg', tol=1e-10, mass='lumped', **over):
    """returns (op, b, mu, l, u): minimise 1/2|Gx-b|_M^2 + mu/2|x|^2 over l<=x<=u"""
    op = make_op(name, N, nt, solver, tol, mass, **over)
    c = op.cfg
    X = op.geo['X'] if op.io is None else op.geo['X'][op.io]
    if not c['par']:
        T = None
    elif op.obs == 'all':
        T = np.arange(1, op.nt + 1) * op.tau
    else:
        T = None                                               # one target state at the final time
    if c.get('target') == 'elliptic':
        b = target_elliptic(target_kind, X)
    else:
        b = target(target_kind, X, T, c.get('scale_rough', c['scale']) if target_kind == 'rough' else c['scale']).reshape(-1)
    if noise:
        e = np.random.default_rng(seed).standard_normal(op.m)
        b = b + noise * e * np.sqrt((b @ op.M(b)) / (e @ op.M(e)))
    lo, hi = c['box']
    return op, b, mu, lo * op.sx, hi * op.sx


def prolongation(Xc, Nc, Xf, Nf, dim):
    """multilinear interpolation from the nodes of the Nc mesh (free dofs Xc, zero elsewhere) to the points Xf"""
    idx = -np.ones((Nc + 1,) * dim, int)
    idx[tuple(np.rint(Xc * Nc).astype(int).T)] = np.arange(len(Xc))
    P = Xf * Nc
    c0 = np.minimum(np.floor(P + 1e-9).astype(int), Nc - 1)
    w = P - c0
    R, C, V = [], [], []
    for corner in np.ndindex(*(2,) * dim):
        cc = c0 + np.array(corner)
        wt = np.prod(np.where(np.array(corner) == 1, w, 1 - w), axis=1)
        j = idx[tuple(cc.T)]
        ok = (j >= 0) & (wt > 1e-14)
        R.append(np.flatnonzero(ok))
        C.append(j[ok])
        V.append(wt[ok])
    return sp.csr_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C))), shape=(len(Xf), len(Xc)))
