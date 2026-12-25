"""Source identification from partial observations with a certified discrepancy principle: building blocks.

Model: heat equation with variable diffusion, unknown source 0 <= u <= 1.5 in the whole space-time cylinder (or, for
par_term_var, 0 <= u <= 0.3), state observed on part of it.  Data sets i = 0, 1, ...: b_i = G u_i + noise, |noise| = delta_i known,
u_i = two sources that are switched on for a while.  For mu_j = 10^(-2-j/3), j = 0, 1, ..., x_mu minimises
1/2|G x - b|^2 + mu/2 |x|^2 over the box.  Rule (sequential discrepancy principle): take the first mu_j with
|G x_mu - b| <= tau delta.  |G x_mu - b| is nondecreasing in mu, so all larger mu_j are rejected.

Enclosure of the residual norm of the exact minimiser x*, r* = G x* - b, from any feasible x with r = G x - b and any y:
F(x) - F(x*) >= |r - r*|^2/2 and D(y*) - D(y) >= |y - y*|^2/2 with y* = r*, hence |r-r*|^2 + |y-r*|^2 <= 2g with g = F(x) - D(y), i.e.
|r* - (r+y)/2|^2 <= g - |r-y|^2/4.   The test |r*| <= tau delta is decided as soon as this ball lies on one side."""
import os
import sys
import numpy as np
import numba as nb
import scipy.linalg as sla
import scipy.sparse as sp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spancut import core, fem  # noqa: E402
from spancut.newton import Clock, _segvec  # noqa: E402

MUS = 10.0 ** (-2 - np.arange(10) / 3)                                # 1e-2 ... 1e-5


# ---------------------------------------------------------------- data

def sources(op, i, umax):
    """u_i as an array (time steps, control nodes); random but fixed: two discs, each switched on during an interval"""
    g = np.random.default_rng(100 + i)
    X = op.geo['Xc']
    T = np.arange(1, op.nt + 1) * op.tau
    U = np.zeros((op.nt, op.nc))
    for _ in range(2):
        c, r = g.uniform(.3, .7, 2), g.uniform(.08, .15)
        t0, d, a = g.uniform(.05, .5), g.uniform(.2, .5), g.uniform(.5, 1.) * umax
        U += a * np.outer((T >= t0) & (T <= t0 + d), ((X - c) ** 2).sum(1) <= r * r)
    return np.minimum(U, umax)


def data(op, i, noise, umax):
    """b_i, delta_i = |noise|_M and the exact control x_i"""
    x = (sources(op, i, umax) * op.sx1).ravel()
    y = op.G(x)
    e = np.random.default_rng(1000 + i).standard_normal(op.m)
    d = noise * np.sqrt(y @ op.M(y))
    return y + e * d / np.sqrt(e @ op.M(e)), d, x


class Transfer:
    """interpolation of observed states from a coarse space-time grid to a fine one, and averaging of data in the other direction"""

    def __init__(s, kc, kf):
        Xc, Xf = [k.geo['X'] if k.io is None else k.geo['X'][k.io] for k in (kc, kf)]
        s.P, s.kc, s.kf = fem.prolongation(Xc, kc.geo['N'], Xf, kf.geo['N'], kf.geo['dim']), kc, kf
        s.time = kf.nobs > 1
        r = kf.nt // kc.nt
        t = np.clip(np.arange(1, kf.nt + 1) / r - 1, 0, None)
        s.k = np.minimum(t.astype(int), kc.nt - 1)
        s.k1 = np.minimum(s.k + 1, kc.nt - 1)
        s.w = (t - s.k)[:, None]
        one = np.ones(kf.m)
        s.den = s._adj(kf.M(one))

    def up(s, z):
        Z = (s.P @ z.reshape(s.kc.nobs, -1).T).T
        return ((1 - s.w) * Z[s.k] + s.w * Z[s.k1]).ravel() if s.time else Z.ravel()

    def _adj(s, v):
        V = v.reshape(s.kf.nobs, -1)
        if s.time:
            W = np.zeros((s.kc.nt, V.shape[1]))
            np.add.at(W, s.k, (1 - s.w) * V)
            np.add.at(W, s.k1, s.w * V)
            V = W
        return (s.P.T @ V.T).T.ravel()

    def down(s, b):
        return s._adj(s.kf.M(b)) / s.den


def hierarchy(name, N, levels):
    ops = [fem.make_op(name, N >> j, N >> j, 'lu') for j in range(levels - 1, -1, -1)]
    return ops, [Transfer(a, b) for a, b in zip(ops, ops[1:])]


def restrict(tr, b):
    B = [b]
    for t in reversed(tr):
        B.insert(0, t.down(B[0]))
    return B


# ---------------------------------------------------------------- certified decision

class Test:
    """is |r*| <= T ?  accumulates enclosures of |r*|.  T=None: no decision wanted."""

    def __init__(s, T=None):
        s.T, s.lo, s.hi, s.dec = T, 0.0, np.inf, None

    def ball(s, m, rad2):
        """|r* - m| <= rad, given |m|"""
        r = np.sqrt(max(rad2, 0.0))
        s.lo, s.hi = max(s.lo, m - r), min(s.hi, m + r)
        if s.T is not None and s.dec is None:
            s.dec = 'accept' if s.hi <= s.T else 'reject' if s.lo > s.T else None
        return s.dec


# ---------------------------------------------------------------- the model step, organised for problems with many variables

@nb.njit(cache=True, fastmath=True)
def _eval(q, dq, a, mu, l, u, x, act):
    """q + a dq -> x = argmin mu/2 x^2 + q x on the box, mask of the free variables; returns the minimum"""
    s = 0.0
    for i in range(q.shape[0]):
        t = q[i] + a * dq[i]
        z = -t / mu
        act[i] = l[i] < z < u[i]
        z = min(max(z, l[i]), u[i])
        x[i] = z
        s += (.5 * mu * z + t) * z
    return s


@nb.njit(cache=True, fastmath=True)
def _axpy(q, dq, a):
    for i in range(q.shape[0]):
        q[i] += a * dq[i]


@nb.njit(cache=True, fastmath=True)
def _products(xh, x):
    a = b = 0.0
    for i in range(x.shape[0]):
        d = x[i] - xh[i]
        a += d * d
        b += xh[i] * d
    return a, b


@nb.njit(cache=True, fastmath=True)
def _move(xh, x, e):
    s = 0.0
    for i in range(x.shape[0]):
        xh[i] += e * (x[i] - xh[i])
        s += xh[i] * xh[i]
    return s


@nb.njit(cache=True, fastmath=True)
def _full_step(P, d, q, dq, mu, l, u, x, act, w=512):
    """dq = P'd, minimum, minimiser x and free variables at q + dq, and P x, in one pass through P (blocks that fit into the cache)"""
    K, n = P.shape
    Px, s = np.zeros(K), 0.0
    for a in range(0, n, w):
        b = min(n, a + w)
        t = dq[a:b]
        t[:] = 0.0
        k = 0
        while k + 4 <= K:
            p0, p1, p2, p3 = P[k, a:b], P[k + 1, a:b], P[k + 2, a:b], P[k + 3, a:b]
            d0, d1, d2, d3 = d[k], d[k + 1], d[k + 2], d[k + 3]
            for i in range(b - a):
                t[i] += d0 * p0[i] + d1 * p1[i] + d2 * p2[i] + d3 * p3[i]
            k += 4
        for j in range(k, K):
            p0, d0 = P[j, a:b], d[j]
            for i in range(b - a):
                t[i] += d0 * p0[i]
        z = x[a:b]
        s += _eval(q[a:b], t, 1., mu, l[a:b], u[a:b], z, act[a:b])
        k = 0
        while k + 4 <= K:
            p0, p1, p2, p3 = P[k, a:b], P[k + 1, a:b], P[k + 2, a:b], P[k + 3, a:b]
            s0 = s1 = s2 = s3 = 0.0
            for i in range(b - a):
                s0 += p0[i] * z[i]
                s1 += p1[i] * z[i]
                s2 += p2[i] * z[i]
                s3 += p3[i] * z[i]
            Px[k] += s0
            Px[k + 1] += s1
            Px[k + 2] += s2
            Px[k + 3] += s3
            k += 4
        for j in range(k, K):
            p0, s0 = P[j, a:b], 0.0
            for i in range(b - a):
                s0 += p0[i] * z[i]
            Px[j] += s0
    return s, Px


class Model:
    """min_c |c|^2/2 + <c, gb> - min_x (mu/2 |x|^2 + <P'c, x>) by semismooth Newton, like core.Model without its working set, but q = P'c, x, P x
    and K = P_I P_I' are carried from step to step, so that a Newton step costs one pass through the stored matrix."""

    def __init__(s, mem, mu, l, u, c):
        s.mem, s.mu, s.l, s.u, s.c = mem, mu, l, u, c
        n = mem.P.shape[1]
        s.q = c @ mem.P[:len(c)]
        s.x, s.act, s.actK = np.empty(n), np.empty(n, bool), np.zeros(n, bool)
        s.s = _eval(s.q, s.q, 0., mu, l, u, s.x, s.act)
        s.Px = mem.P[:len(c)] @ s.x
        s.K = np.zeros((len(c), len(c)))
        s.x2, s.act2 = np.empty(n), np.empty(n, bool)
        s.dq = np.empty(n)
        s.newton = 0

    def extend(s):
        k0, k = len(s.c), s.mem.k
        if k > k0:
            P = s.mem.P
            s.Px = np.r_[s.Px, P[k0:k] @ s.x]
            K = np.zeros((k, k))
            K[:k0, :k0] = s.K
            K[:, k0:] = P[:k] @ (P[k0:k] * s.actK).T
            K[k0:] = K[:, k0:].T
            s.K, s.c = K, np.r_[s.c, np.zeros(k - k0)]

    def compress(s, Q):
        """the basis was replaced by its combinations Q; c lies in the span, so q and x stay"""
        s.c, s.Px, s.K = Q.T @ s.c, Q.T @ s.Px, Q.T @ s.K @ Q

    def gram(s):
        ch = s.act != s.actK
        P = s.mem.P[:len(s.c)]
        full = np.count_nonzero(ch) > .5 * np.count_nonzero(s.act)
        if full:
            s.K[:] = 0
        for a in range(0, P.shape[1], 16384):                         # blocks that fit into the cache
            j = np.flatnonzero(s.act[a:a + 16384] if full else ch[a:a + 16384])
            if len(j):
                B = P[:, a:a + 16384][:, j]
                s.K += B @ B.T if full else (B * np.where(s.act[a + j], 1., -1.)) @ B.T
        s.actK[:] = s.act

    def solve(s, gb, tol, maxit=100):
        s.extend()
        P = s.mem.P[:len(s.c)]
        f = .5 * s.c @ s.c + s.c @ gb - s.s
        g = s.c + gb - s.Px
        for _ in range(maxit):
            ng = np.linalg.norm(g)
            if ng <= tol:
                break
            s.newton += 1
            s.gram()
            d = -sla.solve(np.eye(len(g)) + s.K / s.mu, g, assume_a='pos', check_finite=False)
            gd, a = g @ d, 1.0
            sn, Px = _full_step(P, d, s.q, s.dq, s.mu, s.l, s.u, s.x2, s.act2)
            while True:
                c = s.c + a * d
                if a < 1:
                    sn, Px = _eval(s.q, s.dq, a, s.mu, s.l, s.u, s.x2, s.act2), None
                fn = .5 * c @ c + c @ gb - sn
                if fn <= f + 1e-4 * a * gd:
                    break
                if abs(fn - f) <= 1e-13 * (abs(f) + abs(c @ gb)) and np.linalg.norm(c + gb - (P @ s.x2 if Px is None else Px)) < ng:
                    break
                a *= .5
                if a < 1e-10:
                    return -f, g
            _axpy(s.q, s.dq, a)
            s.c, s.s, f = c, sn, fn
            s.x, s.x2, s.act, s.act2 = s.x2, s.x, s.act2, s.act
            s.Px = P @ s.x if Px is None else Px
            g = s.c + gb - s.Px
        return -f, g


# ---------------------------------------------------------------- SpanCut with a test, a start value for the model and an external memory

def certify(op, b, mu, l, u, mem, test, tol, start=None, c0=None, extra=None, kmax=0, keep=0, inner=3e-2, maxsteps=300, early=True, tight=1e-9, ml=None, L_=0, alt=False):
    """same iteration as core.spancut (full memory, no averaging).  early=True: stops when the test says 'reject', or at relative gap tol once
    the test is decided; False: at relative gap tol; 'both': at relative gap tol once the test is decided.  At `tight` in any case.
    start: (xh, rh) feasible point with known residual;  extra: vectors of the observation space to be put into S (one adjoint solve each);
    alt (with ml): the residual enters S in every other step, and a second point xs is updated in these steps only; its residual lies in S, so that the
    bounds on the number of iterations hold with the number of these steps (if start is given: N'-1 of them, with F(x(y_1)) - L_2 in place of g_1); resets take place in these steps only;
    c0: coordinates of a first guess of y;  kmax, keep: S is compressed to y, r, v and `keep` Ritz vectors when it has kmax vectors."""
    mem.orth = min(1e-8, 1e-3 * tol)
    xh, rh = start if start is not None else (np.zeros(op.n), -b)
    xh, rh = xh.copy(), rh.copy()
    if start is None:
        mem.add(rh)
    ex = None
    for v in extra or ():
        mem.add(v)
        ex = v
    gb, cr = mem.coef(b), mem.coef(rh)
    c = np.zeros(mem.k)
    if ex is not None:
        c = mem.coef(ex)
    elif c0 is not None:
        c[:len(c0)] = c0
    nb = np.sqrt(mem.dot(b, b))
    U, L, model = .5 * (mem.dot(rh, rh) + mu * xh @ xh), -np.inf, Model(mem, mu, l, u, c)
    cL = xs = None
    if alt and start is None:
        xs, rs, crs = xh.copy(), rh.copy(), cr.copy()
    hist = []
    for t in range(1, maxsteps + 1):
        gap = U - L if np.isfinite(L) else 1e-2 * U
        for _ in range(4):
            Lt, g = model.solve(gb, max(inner * np.sqrt(2 * max(gap, 0)), 1e-13 * nb))
            new = U - max(L, Lt)
            if np.linalg.norm(g) <= max(inner * np.sqrt(2 * max(new, 0)) * 3, 3e-13 * nb) or new <= 0:
                break
            gap = new
        c, x = model.c, model.x
        if Lt > L:
            L, cL = Lt, c
        rn = op.G(x) - b
        crn = c - g                                                    # coordinates of G x - b, known from the model step
        dr = rn - rh
        Mdr = op.M(dr)
        dxx, xdx = _products(xh, x)
        den = dr @ Mdr + mu * dxx
        e = min(1., max(0., -(rh @ Mdr + mu * xdx) / den)) if den > 0 else 0.
        xx = _move(xh, x, e)
        rh += e * dr
        cr = cr + e * (crn - cr)
        rr = mem.dot(rh, rh)
        U = .5 * (rr + mu * xx)
        res = ml is None or (alt and t % 2 == 1)                       # the residual is the new direction
        if alt and res:
            if xs is None:
                xs, rs, crs = x.copy(), rn.copy(), crn.copy()
            else:
                dr = rn - rs
                Mdr = op.M(dr)
                dxx, xdx = _products(xs, x)
                den = dr @ Mdr + mu * dxx
                e = min(1., max(0., -(rs @ Mdr + mu * xdx) / den)) if den > 0 else 0.
                _move(xs, x, e)
                rs += e * dr
                crs = crs + e * (crn - crs)
            Us = .5 * (mem.dot(rs, rs) + mu * xs @ xs)
            if Us < U:                                                 # report the better one
                xh, rh, cr, U = xs.copy(), rs.copy(), crs, Us
                rr = mem.dot(rh, rh)
        ry = cr[:len(cL)] @ cL
        yy = cL @ cL
        test.ball(.5 * np.sqrt(max(rr + 2 * ry + yy, 0)), U - L - .25 * (rr - 2 * ry + yy))
        rel = (U - L) / U
        hist.append((rel, test.lo, test.hi))
        if (early is True and test.dec == 'reject') or (rel <= tol and (test.T is None or test.dec or early is False)) or rel <= tight:
            break
        if not res:                                                   # preconditioned gradient of the dual function at c
            ml.setup(L_, model.act, mu)
            new = mem.add(ml(L_, rn - c @ mem.V[:len(c)]))
        else:
            new = mem.add(rn, coef=crn)
        if new == 0:
            break
        k = mem.k
        gb, cr = np.r_[gb, mem.MV[k - 1] @ b], np.r_[cr, mem.MV[k - 1] @ rh]
        if xs is not None:
            crs = np.r_[crs, mem.MV[k - 1] @ rs]
        if kmax and k >= kmax and (res or not alt):                    # alt: resets only after a residual step (then the theorem on limited memory applies)
            model.extend()
            Q = squeeze(mem, keep, [model.c, cL, cr] + ([crs] if xs is not None else []))
            if xs is not None:
                crs = Q.T @ crs
            model.compress(Q)
            gb, cr, cL = mem.coef(b), Q.T @ cr, Q.T @ np.r_[cL, np.zeros(k - len(cL))]
    return dict(x=xh, r=rh, c=model.c, cL=cL, mem=mem, U=U, L=L, rel=rel, steps=t, newton=model.newton, hist=hist, test=test)


def squeeze(mem, keep, cols):
    """S <- span of the given coordinate vectors, of the last direction and of the leading Ritz vectors of GG* on S"""
    k = mem.k
    P = mem.P[:k]
    W = [np.r_[v, np.zeros(k - len(v))] for v in cols] + [np.eye(k)[-1]] + list(np.linalg.eigh(P @ P.T)[1][:, ::-1][:, :keep].T)
    W = np.array(W).T
    s = np.linalg.norm(W, axis=0)
    return mem.compress(W[:, s > 0] / s[s > 0])


# ---------------------------------------------------------------- the rival: semismooth Newton-CG on the reduced system

class Multilevel:
    """Two-level (recursive) preconditioner for I + G chi G*/mu in the observation space: on the coarser grid the system is solved to a relative
    accuracy tol by CG (preconditioned in the same way), the complement is left alone:  r + P((I + G_c chi_c G_c*/mu)^{-1} - I) R r."""

    def __init__(s, ops, tr, tol=.1, maxcg=15):
        s.ops, s.tr, s.tol, s.maxcg, s.n = ops, tr, tol, maxcg, 0
        s.T = []
        for c, f in zip(ops, ops[1:]):                                 # averaging of the mask of the free controls
            PT = fem.prolongation(c.geo['Xc'], c.geo['N'], f.geo['Xc'], f.geo['N'], f.geo['dim']).T.tocsr()
            s.T.append((sp.diags(1 / np.asarray(PT.sum(1)).ravel()) @ PT, f.nt // c.nt))

    def setup(s, L, chi, mu):
        s.mu, s.chi = mu, {L: chi.astype(float)}
        for l in range(L - 1, -1, -1):
            R, k = s.T[l]
            X = s.chi[l + 1].reshape(s.ops[l].nt, k, -1).mean(1)
            s.chi[l] = (R @ X.T).T.ravel()

    def __call__(s, L, r):
        if L == 0:
            return r
        v = s.tr[L - 1].down(r)
        return r + s.tr[L - 1].up(s.solve(L - 1, v) - v)

    def solve(s, L, v):
        o = s.ops[L]
        w, r = np.zeros_like(v), v
        n0 = np.sqrt(v @ o.M(v))
        z = s(L, r)
        p, rz = z, r @ o.M(z)
        for _ in range(s.maxcg):
            H = p + o.G(o.Gt(p) * s.chi[L]) / s.mu
            a = rz / (p @ o.M(H))
            w = w + a * p
            rn = r - a * H
            Mr = o.M(rn)
            if np.sqrt(rn @ Mr) <= s.tol * n0:
                break
            z = s(L, rn)
            zr = z @ Mr
            p = z + max(0., (zr - z @ o.M(r)) / rz) * p
            r, rz = rn, zr
        return w


def ssn(op, b, mu, l, u, e, q=None, eta=.3, stop=None, ctol=0., maxit=25, maxcg=80, clk=None, st=None, pairs=None, recycle=0, ml=None, L=0):
    """(I + G chi G*/mu) d = -(e + b - G x(q)) in the observation space, q = G* e, x(q) = clip(-q/mu); exact line search on the dual function.
    The unknown e is the residual G x - b of the solution.  stop(e, q) is evaluated off the clock, also for the start value.
    pairs: list with the last `recycle` CG directions, kept over all problems (limited-memory BFGS preconditioner).
    ml, L: Multilevel preconditioner and the number of the grid."""
    clk = clk or Clock()
    if q is None:
        q = op.Gt(e)
    n1 = gp = None
    for it in range(maxit + 1):
        if stop is not None:
            clk.stop()
            f = stop(e, q)
            clk.go()
            if f:
                break
        if it == maxit:
            break
        x = np.clip(-q / mu, l, u)
        chi = (x > l) & (x < u)
        g = e + b - op.G(x)
        ng = np.sqrt(g @ op.M(g))
        n1 = n1 or ng
        if ng <= ctol * n1 or ng == 0:
            break
        et = eta if gp is None else min(eta, max(.9 * (ng / gp) ** 1.5, 1e-4))
        gp = ng

        if ml is not None:
            ml.setup(L, chi, mu)

        def H0(r):
            if ml is not None:
                return ml(L, r)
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
        d, dq, r = np.zeros(op.m), np.zeros(op.n), -g
        z = H0(r)
        s = z.copy()
        rz = r @ op.M(z)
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
            st['cg'] += 1
            if recycle:
                new.append((s.copy(), op.M(s), Hs, MHs, 1 / sHs))
            if np.sqrt(r @ op.M(r)) <= et * ng:
                break
            z = H0(r)
            rn = r @ op.M(z)
            s = z + ((rn if ml is None else max(0., rn - z @ op.M(r + a * Hs))) / rz) * s
            rz = rn
        if recycle:
            pairs[:] = (pairs + new)[-recycle:] if len(new) < recycle else new[-recycle:]
        Md = op.M(d)
        a = _segvec(q, dq, (e + b) @ Md, d @ Md, mu, l, u)
        e, q = e + a * d, q + a * dq
        st['newton'] += 1
    return e, q
