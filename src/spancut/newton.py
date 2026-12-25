"""Semismooth Newton / primal-dual active set solvers on the all-at-once optimality system, the reference competitor.

Notation (see fem.py).  Script A is the block bidiagonal time-stepping matrix (A on the diagonal, -E below it), W = w*Mo the
observation mass matrix, D the diagonal control mass matrix.  With the adjoint state p,
    script A y = tau B u,     script A' p = W (y - y_d),     u = clip(-D^{-1} B' p / mu, lo, hi).
If W is invertible, y = y_d + W^{-1} script A' p, and p minimises the convex, piecewise quadratic function
    Phi(p) = 1/2 |script A' p|^2_{W^{-1}} + y_d . script A' p - sum tau D min_u (q u + mu/2 u^2),   q = D^{-1} B' p,
whose gradient is the residual of the state equation and whose (generalised) Hessian is the Schur complement
    S = script A W^{-1} script A' + (tau/mu) B D^{-1} chi B'.
Preconditioner (Pearson-Stoll-Wathen matching; with active sets Porcelli-Simoncini-Tani):
    S_hat = (script A + Lam) W^{-1} (script A + Lam)',   Lam = tau sqrt(mo * C / mu),  C = lumped B D^{-1} chi B'.
Solvers:  newton_schur  (PCG on S), newton_minres (MINRES on the 2x2 KKT system, any observation), pdas_reduced (CG on the
reduced Hessian, two PDE solves per iteration), pdas_direct (sparse factorisation, elliptic problems).
"""
import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
import numba as nb

# ------------------------------------------------------------------------------------------- compiled block sweeps
# no fastmath in loops over the few entries of a sparse row: it made the products three times slower (vectorised gather for 7 entries)


@nb.njit(cache=True)
def _dinv(ip, ix, aa, dg, lam, dilu):
    """inverse pivots for symmetric Gauss-Seidel (dilu=0) or DILU / IC(0)-type (dilu=1) splittings of A + diag(lam_k)
    here and below: aa has one row of entries per time step, or a single row if the matrix is the same in all steps"""
    nt, N = lam.shape
    out = np.empty((nt, N))
    for k in range(nt):
        a = aa[k if aa.shape[0] > 1 else 0]
        for i in range(N):
            d = a[dg[i]] + lam[k, i]
            if dilu:
                for q in range(ip[i], dg[i]):
                    d -= a[q] * a[q] * out[k, ix[q]]
            out[k, i] = 1.0 / d
    return out


@nb.njit(cache=True)
def _sweep(ip, ix, aa, dg, eip, eix, ea, dinv, lam, r, nu, back, om):
    """x_k = W_k (r_k + E x_{k-1}) (or k+1 if back) with W_k = nu steps of the symmetric splitting for A + diag(lam_k)"""
    nt, N = r.shape
    X = np.empty((nt, N))
    f = np.empty(N)
    z = np.empty(N)
    g = np.empty(N)
    for s in range(nt):
        k = nt - 1 - s if back else s
        a = aa[k if aa.shape[0] > 1 else 0]
        kp = k + 1 if back else k - 1
        if s == 0:
            for i in range(N):
                f[i] = r[k, i]
        else:
            for i in range(N):
                t = r[k, i]
                for q in range(eip[i], eip[i + 1]):
                    t += ea[q] * X[kp, eix[q]]
                f[i] = t
        x = X[k]
        di = dinv[k]
        for it in range(nu):
            if it == 0:
                for i in range(N):
                    t = f[i]
                    for q in range(ip[i], dg[i]):
                        t -= a[q] * z[ix[q]]
                    z[i] = t * di[i]
            else:
                for i in range(N):
                    t = f[i] - lam[k, i] * x[i]
                    for q in range(ip[i], ip[i + 1]):
                        t -= a[q] * x[ix[q]]
                    g[i] = t
                for i in range(N):
                    t = g[i]
                    for q in range(ip[i], dg[i]):
                        t -= a[q] * z[ix[q]]
                    z[i] = t * di[i]
            for i in range(N - 1, -1, -1):
                t = 0.0
                for q in range(dg[i] + 1, ip[i + 1]):
                    t += a[q] * z[ix[q]]
                z[i] -= di[i] * t
            if it == 0:
                for i in range(N):
                    x[i] = om * z[i]
            else:
                for i in range(N):
                    x[i] += om * z[i]
    return X


@nb.njit(cache=True)
def _bidiag(ip, ix, aa, eip, eix, ea, x, back):
    """A x_k - E x_{k-1}, or A' x_k - E' x_{k+1} if back (the caller passes the transposed matrices)"""
    nt, N = x.shape
    y = np.empty((nt, N))
    for k in range(nt):
        a = aa[k if aa.shape[0] > 1 else 0]
        kp = k + 1 if back else k - 1
        cp = 0 <= kp < nt
        for i in range(N):
            t = 0.0
            for q in range(ip[i], ip[i + 1]):
                t += a[q] * x[k, ix[q]]
            if cp:
                for q in range(eip[i], eip[i + 1]):
                    t -= ea[q] * x[kp, eix[q]]
            y[k, i] = t
    return y


def _pattern(op):
    """matrix of a time step without zero entries, and the entries of all time steps as rows (one row if they are equal)"""
    if getattr(op, 'data', None) is not None:                  # diffusion that depends on time: see ControlOp
        return op.A, op.data
    A = op.A.tocsr().copy()
    A.data[abs(A.data) < 1e-14 * abs(A.data).max()] = 0
    A.eliminate_zeros()
    A.sort_indices()
    return A, A.data[None]


class Blocks:
    """approximate inverses of the diagonal blocks A + diag(lam_k), k = 1..nt, applied inside time sweeps"""

    def __init__(s, op, inner='hypre', nu=1, om=1.0):
        s.op, s.inner, s.nu, s.om = op, inner, nu, om
        if getattr(op, 'data', None) is not None and inner not in ('sgs', 'dilu'):
            raise NotImplementedError('matrices that depend on time: only sgs and dilu')
        A, data = _pattern(op)
        s.A = A
        N = A.shape[0]
        s.dg = np.array([A.indptr[i] + np.searchsorted(A.indices[A.indptr[i]:A.indptr[i + 1]], i) for i in range(N)], np.int32)
        E = op.E if op.E is not None else sp.csr_matrix((N, N))
        s.E = E.tocsr()
        s.cycles = s.setups = 0
        s.arg = (A.indptr, A.indices, data, s.dg, s.E.indptr, s.E.indices, s.E.data)
        s.pcs = {}

    def setup(s, lam):
        s.lam = lam
        if s.inner in ('sgs', 'dilu'):
            s.dinv = _dinv(*s.arg[:4], lam, int(s.inner == 'dilu'))
        elif s.inner == 'chol':
            from sksparse.cholmod import cho_factor
            old, new = getattr(s, 'fac', {}), {}               # time steps with equal active sets share one factorisation
            s.pcs = []
            for l in lam:
                key = l.tobytes()
                if key not in new:
                    if key in old:
                        new[key] = old[key]
                    else:
                        new[key] = cho_factor((s.A + sp.diags(l)).tocsc())
                        s.setups += 1
                s.pcs.append(new[key])
            s.fac = new
        else:
            s._pc_setup(lam)

    def _pc_setup(s, lam):
        from petsc4py import PETSc
        from .fem import setup_pc
        I = PETSc.IntType
        old = getattr(s, 'keys', [None] * len(lam))
        s.keys = [l.tobytes() for l in lam]
        pcs = {}
        s.plist = []
        for k, l in enumerate(lam):
            key = s.keys[k]
            if key not in pcs:
                if old[k] == key:                      # active set of this time step unchanged: keep the hierarchy
                    pcs[key] = s.plist_old[k]
                else:
                    d = s.A.data.copy()
                    d[s.dg] += l
                    m = PETSc.Mat().createAIJ(s.A.shape, csr=(s.A.indptr.astype(I), s.A.indices.astype(I), d), comm=PETSc.COMM_SELF)
                    pc = PETSc.PC().create(PETSc.COMM_SELF)
                    pc.setOperators(m)
                    setup_pc(pc, s.inner)
                    pc.setUp()
                    pcs[key] = (pc, m)
                    s.setups += 1
            s.plist.append(pcs[key])
        s.plist_old = s.plist
        s.vb = PETSc.Vec().createSeq(s.A.shape[0])
        s.vx = s.vb.duplicate()
        s.vr = s.vb.duplicate()

    def _one(s, k, f):
        if s.inner == 'chol':
            return s.pcs[k].solve(f)
        pc, m = s.plist[k]
        s.vb.array[:] = f
        pc.apply(s.vb, s.vx)
        s.cycles += 1
        x = s.vx.array.copy()
        for _ in range(s.nu - 1):
            s.vx.array[:] = x
            m.mult(s.vx, s.vr)
            s.vb.array[:] = f - s.vr.array
            pc.apply(s.vb, s.vx)
            s.cycles += 1
            x += s.vx.array
        return x

    def sweep(s, r, back):
        if s.inner in ('sgs', 'dilu'):
            s.cycles += s.nu * len(r)
            return _sweep(*s.arg, s.dinv, s.lam, r, s.nu, back, s.om)
        nt = len(r)
        X = np.empty_like(r)
        c = None
        for k in (range(nt - 1, -1, -1) if back else range(nt)):
            c = s._one(k, r[k] if c is None else r[k] + s.E @ c)
            X[k] = c
        return X


# ------------------------------------------------------------------------------------------- KKT system


@nb.njit(cache=True, fastmath=True)
def _dphi(a, q, dq, w, mu, lo, hi):
    """derivative and second derivative of -sum w min_u((q+a dq)u + mu/2 u^2) with respect to a"""
    s = c = 0.0
    for k in range(q.shape[0]):
        for i in range(q.shape[1]):
            u = -(q[k, i] + a * dq[k, i]) / mu
            if u < lo:
                u = lo
            elif u > hi:
                u = hi
            else:
                c += w[i] * dq[k, i] * dq[k, i] / mu
            s -= w[i] * dq[k, i] * u
    return s, c


def _exact_step(q, dq, ap, wap, ad, wad, yd, mu, lo, hi, w, amax=16.0):
    """minimiser of the convex function a -> Phi(p + a d) by safeguarded Newton; no matrix products"""
    g0, h0 = wap @ ad + yd @ ad, wad @ ad
    a, lb, ub = 1.0, 0.0, np.inf
    for _ in range(40):
        s, c = _dphi(a, q, dq, w, mu, lo, hi)
        g = g0 + a * h0 + s
        if g > 0:
            ub = a
        else:
            lb = a
        n = a - g / (h0 + c)
        if not lb < n < ub:
            n = .5 * (lb + ub) if np.isfinite(ub) else min(2 * a, amax)
        if abs(n - a) <= 1e-6 * a:
            return n
        a = n
    return a


class KKT:
    """matrices of the optimality system of the operator `op`"""

    def __init__(s, op, gam=0.0):
        """gam > 0: add the weight gam*tau*M on the unobserved space-time dofs (proximal term, see newton_schur)"""
        s.op = op
        nt, N = op.nt, op.N
        s.nt, s.N, s.nn = nt, N, nt * N
        A, data = _pattern(op)
        E = op.E if op.E is not None else sp.csr_matrix((N, N))
        At, Et = A.T.tocsr(), E.T.tocsr()
        At.sort_indices()
        s.f_ = (A.indptr, A.indices, data, E.indptr, E.indices, E.data)
        s.b_ = (At.indptr, At.indices, At.data[None] if len(data) == 1 else data, Et.indptr, Et.indices, Et.data)      # several rows: symmetric
        s.tau, s.D, s.sx = op.tau, op.D, op.sx1
        full = op.io is None and op.obs == 'all'
        s.full = full
        # observation block on all dofs
        mo = np.zeros(N)
        mo[slice(None) if op.io is None else op.io] = op.geo['mol']
        s.wd = op.w * np.tile(mo, (nt, 1))
        if op.obs == 'final':
            s.wd[:-1] = 0
        s.lumped = op.mo_diag is not None
        s.unobs = None
        s.gam = gam
        if gam:
            if not s.lumped:
                raise NotImplementedError('proximal term needs a lumped observation mass matrix')
            s.unobs = (s.wd == 0).reshape(-1)
            s.wd = np.where(s.wd == 0, gam * op.tau * op.geo['ml'], s.wd)
        if not s.lumped:
            Mo = op.Mo
            if op.io is not None:
                R = sp.csr_matrix((np.ones(op.mo), (op.io, np.arange(op.mo))), shape=(N, op.mo))
                Mo = (R @ Mo @ R.T).tocsr()
            e = np.ones(nt) if op.obs == 'all' else np.r_[np.zeros(nt - 1), 1.]
            s.WW = sp.kron(sp.diags(e), op.w * Mo).tocsr()
            if full:
                from sksparse.cholmod import cho_factor
                s.Mf = cho_factor(op.Mo.tocsc())
        s.b11 = op.B @ sp.diags(1 / op.D)

    def A(s, p):
        return _bidiag(*s.f_, p.reshape(s.nt, s.N), False).reshape(-1)

    def At(s, p):
        return _bidiag(*s.b_, p.reshape(s.nt, s.N), True).reshape(-1)

    def W(s, y):
        return s.wd.ravel() * y if s.lumped else s.WW @ y

    def Winv(s, r):
        """inverse of the observation block (full observation only)"""
        if s.lumped:
            return r / s.wd.ravel()
        return (s.Mf.solve(r.reshape(s.nt, s.N).T).T / s.op.w).reshape(-1)

    def control(s, p, mu, lo, hi):
        """q = D^{-1}B'p, u = clip(-q/mu), inactive mask"""
        P = p.reshape(s.nt, s.N)
        q = P if s.op.Bdiag is not None else s.op.BtP(P) / s.D
        u = np.clip(q * (-1 / mu), lo, hi)
        return q, u, (u > lo) & (u < hi)

    def full_data(s, yd):
        """extend data given on the observed dofs by zero"""
        if yd.size == s.nn:
            return yd
        Y = np.zeros((s.nt, s.N))
        idx = slice(None) if s.op.io is None else s.op.io
        if s.op.obs == 'final':
            Y[-1, idx] = yd
        else:
            Y[:, idx] = yd.reshape(s.nt, -1)
        return Y.reshape(-1)

    def BU(s, u):
        return (s.op.BU(u) * s.tau).reshape(-1)

    def C(s, p, chi, mu):
        """(tau/mu) B D^{-1} chi B' p"""
        P = p.reshape(s.nt, s.N)
        if s.op.Bdiag is not None:
            return ((s.tau / mu) * s.op.Bdiag * chi * P).reshape(-1)
        return ((s.tau / mu) * s.op.BU(chi * s.op.BtP(P) / s.D)).reshape(-1)

    def lam(s, chi, mu, gam=0.0, alpha=1.0):
        """matching shift; gam regularises the unobserved part of the (1,1) block"""
        Cl = s.op.BU(chi * 1.0)                                    # row sums of B D^{-1} chi B', since B'1 = D
        w = np.maximum(s.wd, gam * s.op.tau * s.op.geo['ml'])
        return alpha * np.sqrt(s.tau / mu * np.maximum(Cl, 0) * w), w


class Clock:
    """wall clock that can be stopped while iterates are recorded"""

    def __init__(s):
        s.t = 0.0
        s.a = time.perf_counter()

    def stop(s):
        s.t += time.perf_counter() - s.a

    def go(s):
        s.a = time.perf_counter()


def _halt(clk, stop, p):
    """evaluate the external stopping test (true gap of the clipped control) off the clock"""
    if stop is None:
        return False
    clk.stop()
    r = stop(p)
    clk.go()
    return r


def _record(clk, rec, st, **kw):
    clk.stop()
    rec.append(dict(t=clk.t, newton=st['newton'], krylov=st['krylov'], cycles=st['cycles'] + kw.pop('cyc', 0), **kw))
    clk.go()


def newton_schur(op, yd, mu, lo, hi, p=None, inner='hypre', nu=1, om=1.0, eta=0.1, ew=True, tol=1e-8, maxit=40, maxcg=200, alpha=1.0,
                 clk=None, st=None, rec=None, level=0, kkt=None, blk=None, verbose=False, keep=True, stop=None, ls='armijo', prox=1, decay=1.0, gmin=1e-3):
    """Semismooth Newton-PCG on Phi with exact line search safeguards.  eta: inner relative tolerance, tightened with the outer
    residual if ew=True (Eisenstat-Walker).  Every Newton iterate is recorded in rec (copying p is off the clock).
    Final-time or partial observation: give kkt=KKT(op, gam) and yd on all dofs.  The term gam*tau/2 |y - y_prev|^2 on the
    unobserved dofs makes the (1,1) block invertible; y_prev is replaced by the current state every `prox` Newton steps
    (proximal point / augmented Lagrangian iteration), so the limit solves the original problem."""
    clk = clk or Clock()
    st = st if st is not None else dict(newton=0, krylov=0, cycles=0, setups=0)
    rec = rec if rec is not None else []
    K = kkt or KKT(op)
    Bk = blk or Blocks(op, inner, nu, om)
    nt, N = K.nt, K.N
    taud = K.tau * K.D

    def phi(ap, wap, q, u):
        return .5 * (ap @ wap) + yd @ ap - np.sum(((q + (.5 * mu) * u) * u) @ taud)
    if p is None:
        p = np.zeros(K.nn)
    ap = K.At(p)
    wap = K.Winv(ap)
    q, u, chi = K.control(p, mu, lo, hi)
    if not p.any():
        chi = np.ones_like(chi)                                # cold start: first iterate = unconstrained solution
    f = phi(ap, wap, q, u)
    g = K.A(yd + wap) - K.BU(u)
    ng0 = ng = np.linalg.norm(g)
    gprev = None
    for it in range(maxit):
        lam, _ = K.lam(chi, mu, 0.0, alpha)
        c0, s0 = Bk.cycles, Bk.setups
        Bk.setup(lam)
        wf = K.wd

        def pc(r, wf=wf):
            z = Bk.sweep(r.reshape(nt, N), False)
            z *= wf
            return Bk.sweep(z, True).reshape(-1)
        et = eta
        if ew and gprev is not None:
            et = min(eta, max(0.9 * (ng / gprev) ** 1.5, 1e-4))
        # PCG for S d = -g; ad = script A' d is carried along
        d = np.zeros(K.nn)
        ad = np.zeros(K.nn)
        r = -g
        z = pc(r)
        s = z.copy()
        rz = rz0 = r @ z
        chif = chi.astype(float)
        for j in range(maxcg):
            as_ = K.At(s)
            Ss = K.A(K.Winv(as_)) + K.C(s, chif, mu)
            a = rz / (s @ Ss)
            d += a * s
            ad += a * as_
            r -= a * Ss
            st['krylov'] += 1
            z = pc(r)
            rn = r @ z
            if rn <= et ** 2 * rz0:
                break
            s *= rn / rz
            s += z
            rz = rn
        # line search on the convex function Phi
        gd = g @ d
        a = 1.0
        wad = K.Winv(ad)
        if ls == 'exact':
            a = _exact_step(q, K.control(d, mu, lo, hi)[0], ap, wap, ad, wad, yd, mu, lo, hi, taud)
        while True:
            pn = p + a * d
            apn, wapn = ap + a * ad, wap + a * wad
            q, u, chin = K.control(pn, mu, lo, hi)
            fn = phi(apn, wapn, q, u)
            if ls != 'armijo' or fn <= f + 1e-4 * a * gd + 1e-14 * abs(f) or a < 1e-6:
                break
            a *= .5
        changed = np.count_nonzero(chin != chi)
        p, ap, wap, f, chi = pn, apn, wapn, fn, chin
        g = K.A(yd + wap) - K.BU(u)
        gprev, ng = ng, np.linalg.norm(g)
        if K.unobs is not None and prox and (it + 1) % prox == 0:
            yd = np.where(K.unobs, yd + wap, yd)
            if decay < 1 and K.gam > gmin:                     # shrink the proximal weight as the iteration settles
                r_ = max(decay, gmin / K.gam)
                K.gam *= r_
                K.wd = np.where(K.unobs.reshape(nt, N), r_ * K.wd, K.wd)
                wap = np.where(K.unobs, wap / r_, wap)
            f = phi(ap, wap, q, u)
            g = K.A(yd + wap) - K.BU(u)
            ng = np.linalg.norm(g)
        st['yd'] = yd
        st['wap'] = wap
        st['newton'] += 1
        st['cycles'] += Bk.cycles - c0
        st['setups'] += Bk.setups - s0
        _record(clk, rec, st, p=p.copy() if keep else None, level=level, mu=mu, cg=j + 1, step=a, res=ng / ng0, changed=int(changed), dual=-f)
        if verbose:
            print('   L%d mu=%.0e newton %2d cg %3d step %.3g res %.2e changed %d dual %.8e t %.3f' % (level, mu, it + 1, j + 1, a, ng / ng0, changed, -f, clk.t + time.perf_counter() - clk.a))
        if _halt(clk, stop, p) or ng <= tol * ng0:
            break
    return p, rec, st


def prolong(kc, kf):
    """interpolation of the adjoint state from the coarse space-time grid to the fine one"""
    from .fem import prolongation
    P = prolongation(kc.geo['X'], kc.geo['N'], kf.geo['X'], kf.geo['N'], kc.geo['dim'])
    ratio = kf.nt // kc.nt

    def f(p):
        Z = (P @ p.reshape(kc.nt, kc.N).T).T
        if ratio == 1:
            return Z.reshape(-1)
        Zp = np.vstack([Z, np.zeros((1, kf.N))])               # p_k sits at time t_{k-1}; p = 0 at the final time
        j = np.arange(kf.nt)
        k, w = j // ratio, (j % ratio) / ratio
        return ((1 - w)[:, None] * Zp[k] + w[:, None] * Zp[k + 1]).reshape(-1)
    return f


def nested_newton(probs, mus=None, ctol=1e-2, cit=6, gam=0.0, path=(), ptol=1e-2, pit=15, **kw):
    """probs: list of (op, yd, mu, lo, hi) from the coarsest to the finest grid.  Continuation in mu on the coarsest grid.
    path: multiples of mu solved to tolerance ptol on every grid before mu itself (pays off for small mu).
    All setup that depends on the matrices of the finest level is charged, assembly of the discrete PDE is not."""
    clk = Clock()
    st = dict(newton=0, krylov=0, cycles=0, setups=0, fine_newton=0, fine_krylov=0, fine_cycles=0)
    rec = []
    p = None
    for L, (op, yd, mu, lo, hi) in enumerate(probs):
        last = L == len(probs) - 1
        K, Bk = KKT(op, gam), Blocks(op, kw.get('inner', 'hypre'), kw.get('nu', 1), kw.get('om', 1.0))
        if gam:
            yd = K.full_data(yd)
            if L:
                yd = np.where(K.unobs, prolong_obs(probs[L - 1][0], op, True)(st['yd'] + st['wap']), yd)
        if L == 0 and mus is not None:
            for m in mus:
                if m > mu * 1.01:
                    p, rec, st = newton_schur(op, yd, m, lo, hi, p, clk=clk, st=st, rec=rec, level=-1, kkt=K, blk=Bk, **dict(kw, tol=.1, maxit=3, stop=None))
        for f in path:                                         # path following in mu on every grid: f = multiple of mu
            p, rec, st = newton_schur(op, yd, f * mu, lo, hi, p, clk=clk, st=st, rec=rec, level=L, kkt=K, blk=Bk, **dict(kw, tol=ptol, maxit=pit, stop=None))
            yd = st['yd']
        b = dict(st)
        a = kw if last else dict(kw, tol=ctol, maxit=cit, stop=None)
        p, rec, st = newton_schur(op, yd, mu, lo, hi, p, clk=clk, st=st, rec=rec, level=L if not last else 99, kkt=K, blk=Bk, **a)
        if last:
            for k in ('newton', 'krylov', 'cycles'):
                st['fine_' + k] = st[k] - b[k]
        else:
            p = prolong(op, probs[L + 1][0])(p)
    return p, rec, st


def minres(mv, pc, b, rtol, maxit):
    """preconditioned MINRES (Elman, Silvester, Wathen, Alg. 4.1), zero start; stops when the preconditioned residual norm has
    dropped by rtol.  (scipy's version stops relative to an estimate of |A||x|, which is far too early here.)"""
    x = np.zeros_like(b)
    v0, v1 = np.zeros_like(b), b.copy()
    z1 = pc(v1)
    g1 = np.sqrt(v1 @ z1)
    eta = eta0 = g1
    g0 = 1.0
    s0 = s1 = 0.0
    c0 = c1 = 1.0
    w0, w1 = np.zeros_like(b), np.zeros_like(b)
    for j in range(1, maxit + 1):
        z1 = z1 / g1
        Az = mv(z1)
        d = Az @ z1
        v2 = Az - (d / g1) * v1 - ((g1 / g0) * v0 if j > 1 else 0)
        z2 = pc(v2)
        g2 = np.sqrt(max(v2 @ z2, 0))
        a0 = c1 * d - c0 * s1 * g1
        a1 = np.hypot(a0, g2)
        a2 = s1 * d + c0 * c1 * g1
        a3 = s0 * g1
        c0, c1 = c1, a0 / a1
        s0, s1 = s1, g2 / a1
        w2 = (z1 - a3 * w0 - a2 * w1) / a1
        x += (c1 * eta) * w2
        eta = -s1 * eta
        if abs(eta) <= rtol * eta0 or g2 == 0:
            break
        v0, v1, z1, w0, w1, g0, g1 = v1, v2, z2, w1, w2, g1, g2
    return x, j


def newton_minres(op, yd, mu, lo, hi, y=None, p=None, inner='hypre', nu=1, om=1.0, eta=0.1, ew=True, tol=1e-8, maxit=40, maxkry=300,
                  alpha=1.0, gam=0.0, clk=None, st=None, rec=None, level=0, kkt=None, blk=None, keep=True, stop=None, verbose=False, theta=1.0, ls='residual'):
    """Semismooth Newton on the 2x2 KKT system [W, -A'; -A, -C/mu] with MINRES and the block diagonal preconditioner
    diag(theta W_g, S_hat); W_g = W + gam*tau*M on unobserved dofs (needed for final-time or partial observation)."""
    clk = clk or Clock()
    st = st if st is not None else dict(newton=0, krylov=0, cycles=0, setups=0)
    rec = rec if rec is not None else []
    K = kkt or KKT(op)
    Bk = blk or Blocks(op, inner, nu, om)
    nt, N, n = K.nt, K.N, K.nn
    taud = K.tau * K.D
    if yd.size != n:                                              # data given on the observed dofs only
        Yd = np.zeros((nt, N))
        idx = slice(None) if op.io is None else op.io
        if op.obs == 'final':
            Yd[-1, idx] = yd
        else:
            Yd[:, idx] = yd.reshape(nt, -1)
        yd = Yd.reshape(-1)
    Wyd = K.W(yd)
    y = np.zeros(n) if y is None else y
    p = np.zeros(n) if p is None else p
    q, u, chi = K.control(p, mu, lo, hi)
    if not p.any():
        chi = np.ones_like(chi)
        u = np.zeros_like(u)
    R0 = None
    rprev = None
    for it in range(maxit):
        chif = chi.astype(float)
        uA = np.where(chi, 0.0, u)
        rhs = np.concatenate([Wyd, -K.BU(uA)])

        def mv(z):
            a, b = z[:n], z[n:]
            return np.concatenate([K.W(a) - K.At(b), -K.A(a) - K.C(b, chif, mu)])
        lam, wg = K.lam(chif, mu, gam, alpha)
        c0, s0 = Bk.cycles, Bk.setups
        Bk.setup(lam)
        wg = np.maximum(wg, 1e-12 * wg.max())                  # gam=0 with unobserved dofs: keep the block invertible
        iw = 1 / (theta * wg.ravel())

        def pc(z):
            w = Bk.sweep(z[n:].reshape(nt, N), False)
            w *= wg
            return np.concatenate([z[:n] * iw, Bk.sweep(w, True).reshape(-1)])
        z0 = np.concatenate([y, p])
        r = rhs - mv(z0)
        nr = np.linalg.norm(r)
        R0 = R0 or nr
        et = eta if (not ew or rprev is None) else min(eta, max(.9 * (nr / rprev) ** 1.5, 1e-4))
        rprev = nr
        dz, ks = minres(mv, pc, r, et, maxkry)
        dy, dp = dz[:n], dz[n:]
        a = 1.0
        if ls == 'residual' and p.any():                       # backtracking on the residual of the nonsmooth KKT system
            best = None
            for t in (1.0, .7, .5, .3, .15, .05):
                yt, pt = y + t * dy, p + t * dp
                ut = K.control(pt, mu, lo, hi)[1]
                v = np.sum((K.W(yt) - Wyd - K.At(pt)) ** 2) + np.sum((K.A(yt) - K.BU(ut)) ** 2)
                if best is None or v < best[0]:
                    best = (v, t)
                elif v > best[0]:
                    break
            a = best[1]
        if ls == 'exact' and p.any():                          # exact step for the dual functional (exact if A'p = W(y-y_d))
            e, Wdy = y - yd, K.W(dy)
            a = _segment(q, K.control(dp, mu, lo, hi)[0], (e + yd) @ Wdy, dy @ Wdy, mu, lo, hi, taud)
        y, p = y + a * dy, p + a * dp
        q, u, chin = K.control(p, mu, lo, hi)
        ch = np.count_nonzero((chin != chi) | (~chin & (u != uA)))
        chi = chin
        st['newton'] += 1
        st['krylov'] += ks
        st['cycles'] += Bk.cycles - c0
        st['setups'] += Bk.setups - s0
        _record(clk, rec, st, p=p.copy() if keep else None, level=level, mu=mu, cg=ks, step=a, res=nr / R0, changed=int(ch))
        if verbose:
            print('   minres newton', it + 1, 'its', ks, 'step %.3g res %.2e changed %d' % (a, nr / R0, ch))
        if _halt(clk, stop, p) or (ch == 0 and a == 1.0 and et <= 1e-3) or nr <= tol * R0:
            break
    return (y, p), rec, st


def _segment(q, dq, g0, h0, mu, lo, hi, w):
    """exact minimiser on [0,1] of g0 a + h0 a^2/2 - sum w min_u((q + a dq)u + mu/2 u^2)"""
    s, c = _dphi(1.0, q, dq, w, mu, lo, hi)
    if g0 + h0 + s <= 1e-12 * abs(g0):
        return 1.0
    lb, ub = 0.0, 1.0
    a = 1.0
    for _ in range(50):
        s, c = _dphi(a, q, dq, w, mu, lo, hi)
        g = g0 + a * h0 + s
        if g > 0:
            ub = a
        else:
            lb = a
        n = a - g / (h0 + c + 1e-300)
        if not lb < n < ub:
            n = .5 * (lb + ub)
        if abs(n - a) <= 1e-6:
            break
        a = n
    return max(n, 1e-4)


def pdas_reduced(op, b, mu, l, u, tols=(1e-2, 1e-4, 1e-6), eta=0.1, ew=True, e=None, maxit=60, maxcg=200, clk=None, st=None, rec=None, keep=True,
                 stop=None, recycle=0):
    """Semismooth Newton-CG on the reduced system (I + G chi G*/mu) d = -grad in the observation space, exact line search.
    Two PDE solves per CG iteration, one more per Newton step.  recycle=j: limited-memory preconditioner from the last j CG
    directions of the previous Newton step (Morales-Nocedal type)."""
    clk = clk or Clock()
    st = st if st is not None else dict(newton=0, krylov=0, cycles=0, setups=0)
    rec = rec if rec is not None else []
    s0, y0 = op.cnt, op.cycles
    if e is None:
        e = -b.copy()
    q = op.Gt(e)
    pairs = []
    gp = None
    for it in range(maxit):
        x = np.clip(-q / mu, l, u)
        chi = (x > l) & (x < u)
        Gx = op.G(x)
        g = e + b - Gx
        ng = np.sqrt(g @ op.M(g))
        et = eta if (not ew or gp is None) else min(eta, max(.9 * (ng / gp) ** 1.5, 1e-4))
        gp = ng

        def H0(r):
            if not pairs:
                return r
            r = r.copy()
            al = []
            for s_, Ms, y_, My, rho in reversed(pairs):
                a_ = rho * (Ms @ r)
                al.append(a_)
                r -= a_ * y_
            for (s_, Ms, y_, My, rho), a_ in zip(pairs, reversed(al)):
                r += (a_ - rho * (My @ r)) * s_
            return r
        d = np.zeros(op.m)
        dq = np.zeros(op.n)
        r = -g
        z = H0(r)
        s = z.copy()
        rz = r @ op.M(z)
        r0 = ng
        new = []
        for j in range(maxcg):
            qs = op.Gt(s)
            Hs = s + op.G(qs * chi) / mu
            MHs = op.M(Hs)
            sHs = s @ MHs
            a = rz / sHs
            d += a * s
            dq += a * qs
            r -= a * Hs
            st['krylov'] += 1
            if recycle:
                new.append((s.copy(), op.M(s), Hs, MHs, 1 / sHs))
            if np.sqrt(r @ op.M(r)) <= et * r0:
                break
            z = H0(r)
            rn = r @ op.M(z)
            s = z + (rn / rz) * s
            rz = rn
        if recycle:
            pairs = new[-recycle:]
        Md = op.M(d)
        a = _segvec(q, dq, (e + b) @ Md, d @ Md, mu, l, u)
        e = e + a * d
        q = q + a * dq
        st['newton'] += 1
        st['solves'] = op.cnt - s0
        st['cycles'] = op.cycles - y0
        _record(clk, rec, st, q=q.copy() if keep else None, cg=j + 1, step=a, solves=op.cnt - s0, res=ng, level=99)
        if _halt(clk, stop, q):                                # the test must use its own operator object
            break
    return e, rec, st


@nb.njit(cache=True, fastmath=True)
def _segvec(q, dq, g0, h0, mu, l, u):
    lb, ub, a, n = 0.0, 1.0, 1.0, 1.0
    for it in range(50):
        s = c = 0.0
        for i in range(q.shape[0]):
            x = -(q[i] + a * dq[i]) / mu
            if x < l[i]:
                x = l[i]
            elif x > u[i]:
                x = u[i]
            else:
                c += dq[i] * dq[i] / mu
            s -= dq[i] * x
        g = g0 + a * h0 + s
        if it == 0 and g <= 1e-12 * abs(g0):
            return 1.0
        if g > 0:
            ub = a
        else:
            lb = a
        n = a - g / (h0 + c + 1e-300)
        if not (lb < n < ub):
            n = .5 * (lb + ub)
        if abs(n - a) <= 1e-6:
            break
        a = n
    return max(n, 1e-4)


def pdas_direct(op, yd, mu, lo, hi, p=None, form='schur', maxit=40, clk=None, st=None, rec=None, keep=True, stop=None, level=99, tol=0, mus=()):
    """Elliptic problems: semismooth Newton with a sparse direct factorisation.  form='schur': Cholesky factorisation of
    S = A W^{-1} A' + (tau/mu) C (lumped observation mass); form='kkt': LU factorisation of the 2x2 system (any mass matrix)."""
    from sksparse.cholmod import cho_factor
    clk = clk or Clock()
    st = st if st is not None else dict(newton=0, krylov=0, cycles=0, setups=0)
    rec = rec if rec is not None else []
    K = KKT(op)
    n = K.nn
    A = op.A.tocsr()
    if form == 'schur':
        S0 = (A @ sp.diags(1 / K.wd.ravel()) @ A.T).tocsc()
    p = np.zeros(n) if p is None else p
    for m in list(mus) + [mu]:
        old = None
        for it in range(maxit if m == mu else 2):
            q, u, chi = K.control(p, m, lo, hi)
            if not p.any():
                chi = np.ones_like(chi)
            C = op.B @ sp.diags((K.tau / m) * chi.ravel() / op.D) @ op.B.T
            uA = np.where(chi, 0., u)
            if form == 'schur':
                pn = cho_factor((S0 + C).tocsc()).solve(K.BU(uA) - K.A(yd))
            else:
                KK = sp.bmat([[op.w * op.Mo, -A.T], [-A, -C]]).tocsc()
                pn = spl.splu(KK).solve(np.concatenate([K.W(yd), -K.BU(uA)]))[n:]
            a = 1.0
            if p.any():
                ap, ad = K.At(p), K.At(pn - p)
                wad = K.Winv(ad)
                a = _segment(q, K.control(pn - p, m, lo, hi)[0], (yd + K.Winv(ap)) @ ad, ad @ wad, m, lo, hi, K.tau * K.D)
            p = p + a * (pn - p)
            st['newton'] += 1
            st['setups'] += 1
            un, key = K.control(p, m, lo, hi)[1:]
            same = np.array_equal(key, chi) and np.array_equal(un[~key], uA[~key])     # a dof may jump from one bound to the other
            _record(clk, rec, st, p=p.copy() if keep else None, level=level if m == mu else -1, mu=m, cg=0, step=a, res=0, changed=int(np.count_nonzero(key != chi)))
            if (m == mu and _halt(clk, stop, p)) or (same and a == 1.0):
                break
    return p, rec, st


def prolong_obs(kc, kf, state=False):
    """interpolation of a function on the observation space (coefficients) from the coarse space-time grid to the fine one;
    state=True: of a full state (all dofs, all time steps)"""
    from .fem import prolongation
    Xc = kc.geo['X'] if kc.io is None or state else kc.geo['X'][kc.io]
    Xf = kf.geo['X'] if kf.io is None or state else kf.geo['X'][kf.io]
    P = prolongation(Xc, kc.geo['N'], Xf, kf.geo['N'], kc.geo['dim'])
    if kf.nt == 1 or (kf.nobs == 1 and not state):
        return lambda e: P @ e
    r = kf.nt // kc.nt
    t = np.clip((np.arange(1, kf.nt + 1) / r) - 1, 0, None)           # coarse values live at the ends of the time steps
    k = np.minimum(t.astype(int), kc.nt - 1)
    k1 = np.minimum(k + 1, kc.nt - 1)
    w = (t - k)[:, None]

    def f(e):
        Z = (P @ e.reshape(kc.nt, -1).T).T
        return ((1 - w) * Z[k] + w * Z[k1]).reshape(-1)
    return f


def nested_reduced(probs, mus=None, ctol=1e-3, cit=10, stop=None, maxit=40, **kw):
    """pdas_reduced with continuation in mu on the coarsest grid and nested iteration; probs: list of (op, b, mu, l, u)"""
    clk = Clock()
    st = dict(newton=0, krylov=0, cycles=0, setups=0)
    rec, e = [], None
    for L, (op, b, mu, l, u) in enumerate(probs):
        last = L == len(probs) - 1
        for m in ([m for m in (mus or []) if m > mu * 1.01] if L == 0 else []) + [mu]:
            n0 = len(rec)
            fin = last and m == mu

            def cstop(q, rec=rec, n0=n0):                              # coarse levels: relative reduction of the residual
                return rec[-1]['res'] <= ctol * rec[n0]['res']
            e, rec, st = pdas_reduced(op, b, m, l, u, e=e, clk=clk, st=st, rec=rec, stop=stop if fin else cstop,
                                      maxit=maxit if fin else (cit if m == mu else 3), **kw)
            if not fin:
                for r in rec[n0:]:
                    r['level'] = L
        if not last:
            e = prolong_obs(op, probs[L + 1][0])(e)
    return e, rec, st


def nested_direct(probs, mus=(), form='schur', stop=None, cit=6):
    """pdas_direct with continuation in mu on the coarsest grid and nested iteration"""
    clk, st, rec, p = Clock(), dict(newton=0, krylov=0, cycles=0, setups=0), [], None
    for L, (op, yd, mu, lo, hi) in enumerate(probs):
        last = L == len(probs) - 1
        p, rec, st = pdas_direct(op, yd, mu, lo, hi, p, form=form, maxit=40 if last else cit, clk=clk, st=st, rec=rec, stop=stop if last else None,
                                 level=99 if last else L, mus=mus if L == 0 else ())
        if not last:
            p = prolong(op, probs[L + 1][0])(p)
    return p, rec, st
