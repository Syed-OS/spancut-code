"""SpanCut core.

    minimize  F(x) = 1/2 ||G x - b||^2_M + r(x),     r(x) = mu/2 |x|^2 + <lin, x> + beta |x|_1  on the box [l, u].

Each step costs one product with G and one with its adjoint (one forward and one adjoint PDE solve).
S = span(V) contains the residuals computed so far; P = G*V is stored.  The lower model
m_S(x) = 1/2 ||Pi_S (G x - b)||^2 + r(x) is minimized without any PDE solve and its minimum is a lower bound for F.

Operator interface: attributes n, m, cnt; methods G(x), Gt(y) and optionally M(y) (observation mass matrix), with
<G x, y>_M = x . Gt(y).  Controls are scaled so that the Euclidean product is the control inner product.
"""
from dataclasses import dataclass, field
import time
import numpy as np
import scipy.linalg as sla


class Box:
    """r(x) = mu/2 |x|^2 + <lin,x> + beta|x|_1 + indicator of [l,u];  mu > 0."""

    def __init__(self, mu, l, u, lin=None, beta=0.0):
        self.mu, self.l, self.u, self.lin, self.beta = mu, l, u, lin, beta

    def argmin(self, q):
        """x(q) = argmin r(x) + <q,x> and the mask of coordinates where x(q) moves with q."""
        if self.lin is not None:
            q = q + self.lin
        if self.beta:
            z = np.sign(q) * np.maximum(np.abs(q) - self.beta, 0.0)
            x = np.clip(-z / self.mu, self.l, self.u)
            return x, (x > self.l) & (x < self.u) & (z != 0)
        x = np.clip(-q / self.mu, self.l, self.u)
        return x, (x > self.l) & (x < self.u)

    def near(self, q, d):
        """columns whose value x(q) can still move when q changes by at most d (componentwise); superset of the free ones."""
        if self.lin is not None:
            q = q + self.lin
        a = np.abs(q) - self.beta if self.beta else None
        lo, up = q + self.mu * self.l + (self.beta * np.sign(self.l) if self.beta else 0.0), q + self.mu * self.u + (self.beta * np.sign(self.u) if self.beta else 0.0)
        near = ~((lo > d) | (up < -d))                     # x = l for q > -mu l (- beta sign), x = u for q < -mu u
        return near & ~(a < -d) if self.beta else near

    def restrict(self, W):
        pick = lambda a: a if a is None or np.isscalar(a) else a[W]
        return Box(self.mu, pick(self.l), pick(self.u), pick(self.lin), self.beta)

    def __call__(self, x):
        v = 0.5 * self.mu * (x @ x)
        if self.lin is not None:
            v += self.lin @ x
        return v + self.beta * np.abs(x).sum() if self.beta else v

    def damped(self, eta, z):
        """r + eta/2 |. - z|^2 up to a constant."""
        return Box(self.mu + eta, self.l, self.u, (self.lin if self.lin is not None else 0.0) - eta * z, self.beta)

    def segment(self, xh, rh_dot, dx, dr2):
        """minimizer e (not restricted to [0,1]) of 1/2|rh+e dr|^2 + r(xh+e dx) without the bounds, given <rh,dr>, |dr|^2 (exact if beta = 0)."""
        a = dr2 + self.mu * (dx @ dx)
        s = rh_dot + self.mu * (xh @ dx) + (self.lin @ dx if self.lin is not None else 0.0)
        if self.beta:
            x1 = xh + dx                                   # convexity of the l1 term: upper bound by its chord
            s += self.beta * (np.abs(x1).sum() - np.abs(xh).sum())
        return -s / a if a > 0 else 0.0


class Memory:
    """Orthonormal residual directions V (rows) with stored products P = G*V (rows)."""

    def __init__(self, op, cap=32):
        self.op, self.k = op, 0
        self.V, self.P = np.empty((cap, op.m)), np.empty((cap, op.n))
        self.mass = getattr(op, "M", None)
        self.MV = np.empty((cap, op.m)) if self.mass is not None else self.V
        self._cn, self._ck = np.zeros(op.n), 0
        self.orth = 1e-12                                 # accepted loss of orthogonality of a new direction

    def dot(self, a, b):
        return a @ (self.mass(b) if self.mass is not None else b)

    def coef(self, r):
        return self.MV[:self.k] @ r

    def colnorm(self):
        """Euclidean norms of the columns of P (lower bounds for the columns of G)."""
        for i in range(self._ck, self.k):
            self._cn += self.P[i] ** 2
        self._ck = self.k
        return np.sqrt(self._cn)

    def _grow(self):
        for name in ("V", "P") + (("MV",) if self.mass is not None else ()):
            A = getattr(self, name)
            B = np.empty((2 * A.shape[0], A.shape[1])); B[:self.k] = A[:self.k]; setattr(self, name, B)
        if self.mass is None:
            self.MV = self.V

    def add(self, r, rel=1e-12, coef=None):
        """append the normalized part of r orthogonal to S (one adjoint solve); returns its norm, or 0 if r is in S.
        coef: the coordinates V'r if they are already known."""
        nr = np.sqrt(self.dot(r, r))
        if nr == 0:
            return 0.0
        d = r - (self.coef(r) if coef is None else coef) @ self.V[:self.k]
        nd = np.sqrt(self.dot(d, d))
        for _ in range(2):
            c = self.coef(d)
            if np.linalg.norm(c) <= self.orth * nd:
                break
            d -= c @ self.V[:self.k]; nd = np.sqrt(self.dot(d, d))
        if nd <= rel * nr:
            return 0.0
        if self.k == self.V.shape[0]:
            self._grow()
        d /= nd
        k = self.k
        self.V[k] = d
        if self.mass is not None:
            self.MV[k] = self.mass(d)
        self.P[k] = self.op.Gt(d)
        self.k = k + 1
        return nd

    def compress(self, C):
        """replace S by the span of the columns of C (coordinates in the current basis); no solve."""
        q, R, _ = sla.qr(C, mode="economic", pivoting=True)
        dg = np.abs(np.diag(R))
        q = q[:, dg > 1e-13 * max(dg[0], 1e-300)]
        k, j = self.k, q.shape[1]
        self.V[:j], self.P[:j] = q.T @ self.V[:k], q.T @ self.P[:k]
        if self.mass is not None:
            self.MV[:j] = q.T @ self.MV[:k]
        self.k = j; self._cn[:] = 0; self._ck = 0
        return q


class Model:
    """Solver for the model step  max_c -1/2|c|^2 - <c,gb> - r*(-P'c)  (semismooth Newton, warm started from step to step).

    Working set: columns whose control value sits at a bound, well inside the active region, are frozen; Newton runs on the
    other columns only.  At the end x is computed for all columns (needed anyway), and frozen columns that would move are
    released.  The result is therefore exact, and the dual value is always a valid lower bound.
    The matrix K = P_I P_I' over the free columns I is updated by the columns that enter or leave I."""

    def __init__(self, mem, r):
        self.mem, self.r, self.newton, self.rounds = mem, r, 0, 0
        self.reset()

    def reset(self):
        """the basis changed: forget everything that depends on it."""
        self.W = None

    def _build(self, q, rad):
        """choose the working set from q = P'c and a radius for the expected change of c."""
        P = self.mem.P[:self.mem.k]; r = self.r
        x, act = r.argmin(q)
        w = act | r.near(q, rad * self.mem.colnorm())
        W = np.flatnonzero(w); self.full = len(W) > 0.7 * len(q)
        if self.full:
            W = np.arange(len(q)); w = np.ones(len(q), bool)
        self.W, self.PW = W, np.empty((self.mem.P.shape[0], len(W)))
        self.PW[:len(P)] = P[:, W] if not self.full else P
        self.xD = np.where(w, 0.0, x); self.rD = r(self.xD); self.rW = r.restrict(W)
        self.sD = P @ self.xD if not self.full else np.zeros(len(P))
        self.act = np.zeros(len(W), bool); self.K = np.zeros((len(P), len(P)))

    def _extend(self):
        """rows of the directions added since the last call."""
        k0, k = len(self.sD), self.mem.k
        if k == k0:
            return
        if self.PW.shape[0] < k:
            B = np.empty((self.mem.P.shape[0], len(self.W))); B[:k0] = self.PW[:k0]; self.PW = B
        new = self.mem.P[k0:k]; self.PW[k0:k] = new[:, self.W] if not self.full else new
        self.sD = np.r_[self.sD, new @ self.xD if not self.full else np.zeros(k - k0)]
        K = np.zeros((k, k)); K[:k0, :k0] = self.K
        if self.act.any():
            K[k0:] = (self.PW[k0:k] * self.act) @ self.PW[:k].T; K[:k0, k0:] = K[k0:, :k0].T
        self.K = K

    def _gram(self, act):
        idx = np.flatnonzero(act != self.act); P = self.PW[:len(self.K)]
        if len(idx) > 0.5 * act.sum():
            Pi = P[:, act]; self.K = Pi @ Pi.T
        elif len(idx):
            Pd = P[:, idx]; self.K = self.K + (Pd * np.where(act[idx], 1.0, -1.0)) @ Pd.T
        self.act = act
        return self.K

    def _newton(self, gb, c, tol, maxit=100):
        P, r = self.PW[:len(gb)], self.rW; h = gb - self.sD; I = np.eye(len(gb))

        def ev(q, c):
            x, act = r.argmin(q)
            return x, act, 0.5 * c @ c + c @ h - r(x) - q @ x - self.rD

        q = c @ P; x, act, f = ev(q, c); g = c + h - P @ x
        for _ in range(maxit):
            ng = np.linalg.norm(g)
            if ng <= tol:
                break
            self.newton += 1
            d = -sla.solve(I + self._gram(act) / r.mu, g, assume_a="pos", check_finite=False)
            dq = d @ P; gd = g @ d; a = 1.0
            while True:
                cn = c + a * d; qn = q + a * dq; xn, an, fn = ev(qn, cn)
                if fn <= f + 1e-4 * a * gd:
                    gn = cn + h - P @ xn
                    break
                # rounding level: accept a decrease of the gradient norm instead of the value
                if abs(fn - f) <= 1e-13 * (1e-300 + abs(f) + abs(c @ gb)):
                    gn = cn + h - P @ xn
                    if np.linalg.norm(gn) < ng:
                        break
                a *= 0.5
                # give up at rounding level only: at c = 0 all controls can be at their bounds, and then d is a gradient step that is far too long
                if a < 1e-10 and (a < 1e-30 or a * abs(gd) <= 1e-16 * (abs(f) + abs(c @ gb))):
                    return c, -f, g
            c, q, x, act, f, g = cn, qn, xn, an, fn, gn
        return c, -f, g

    def solve(self, gb, c, tol, rad):
        """returns c, x (all columns), dual value, gradient g = c - V'(Gx-b).  max - value <= |g|^2/2."""
        P = self.mem.P[:self.mem.k]
        if self.W is None or rad < 0.3 * self.rad:
            self._build(c @ P, rad); self.rad = rad
        self._extend()
        while True:
            self.rounds += 1
            c, L, g = self._newton(gb, c, tol)
            q = c @ P; x, _ = self.r.argmin(q)
            if self.full:
                return c, x, L, g
            y = x - self.xD; y[self.W] = 0.0
            if not y.any():
                return c, x, L, g
            self.rad = max(3 * self.rad, 1e-12); self._build(q, self.rad)


@dataclass
class Result:
    x: np.ndarray
    U: float
    L: float
    y: np.ndarray                      # dual vector attaining L (in the observation space)
    solves: int
    steps: int
    enriched: int = 0
    hist: list = field(default_factory=list)      # (solves, seconds, U, L) after every model step
    marks: list = field(default_factory=list)     # (tol, solves, seconds) when the relative certified gap is reached
    log: list = field(default_factory=list)       # per step: h_t, p_t, delta_t, reset flag (if track=True)
    mem: object = None
    newton: int = 0
    converged: bool = False            # every tolerance was reached by the certified gap

    @property
    def gap(self):
        return self.U - self.L


def spancut(op, b, mu, l=None, u=None, tols=(1e-6,), window=0, thick=0, x0=None, mem=None, r=None,
            add_b=False, maxsteps=500, inner=3e-2, track=False, relative=True, hull=0, enrich=None, pairs=0, work=0.3, direction=None, prox=False):
    """Run SpanCut until the certified gap U-L is below every tolerance in `tols` (relative to U if relative=True); then
    `converged` is True.  Otherwise (maxsteps, or rounding errors) it is False, and U, L are the bounds that were reached.

    window=0 : full memory.  window=m : in the (regular) steps 1, m+1, 2m+1, ... S is reset to span{y_t, G xh_{t+1} - b, v_{t+1}} plus the `thick`
    leading Ritz vectors of GG* on S (thick restart).  mem : reuse a Memory from an earlier problem with the same G.
    work : size of the working set of the model solver (affects time only, not the result).
    inner : the model step is solved until its error is below inner^2 * gap.  hull=j : average over the last j iterates.
    enrich : None (plain method); "always": every new direction v is stored together with its conjugate product T_S v
    (one more forward and adjoint solve), which gives the rate prod_j (1 - sqrt(mu/(mu+sigma_j^2))); a number w > 0:
    enrich only when (enrichments so far + 1) <= w * sqrt(p_t) * log(g_1/tol)  (budget rule).
    pairs=q (with enrich and window): a reset also keeps the q conjugate pairs (vt, T_S v) with the largest p; for every
    k <= q the bound k + sqrt(P_k) log(1/eps) then holds with 2q + 2m + 3 stored vectors.
    direction : function (g, x) -> vector of the observation space, for example a preconditioner applied to the dual gradient
    g = G x - b - y at x = x(y).  In every other iteration S is extended by direction(g, x) instead of the residual.  The
    bounds U, L stay valid and the guarantee holds with the number of the remaining iterations, whatever the function returns.
    prox : in every other iteration x minimizes the lower model plus eta/2 |x - xh|^2 instead of the lower model.  The first eta
    is mu sqrt(p), p the ratio of the determinants of I + GG*/mu on the last two spaces (after a reset in the first step
    rounding can change the order of the basis; then p belongs to its last vector instead of v); then eta is doubled if the exact step
    length of the last such iteration was below 0.7 and halved if it was above 1.  Bounds and guarantee as for `direction`."""
    assert direction is None or not (track or enrich or hull), "direction cannot be combined with track, enrich or hull"
    assert not prox or not (track or enrich or hull or direction), "prox cannot be combined with track, enrich, hull or direction"
    n = op.n; c0 = op.cnt; t0 = time.perf_counter()
    r = r if r is not None else Box(mu, l, u)
    mu = r.mu
    xh = np.clip(np.zeros(n), r.l, r.u) if x0 is None else x0.copy()
    rh = op.G(xh) - b if xh.any() else -b.copy()
    mem = mem if mem is not None else Memory(op)
    mem.orth = min(1e-8, 1e-3 * min(tols)) if relative else 1e-12
    dot = mem.dot
    if add_b and xh.any():
        mem.add(b)
    mem.add(rh)
    U = 0.5 * dot(rh, rh) + r(xh); L = -np.inf; ybest = None
    nb = np.sqrt(dot(b, b)); tols = sorted(tols, reverse=True)
    res = Result(xh, U, L, None, 0, 0, mem=mem); c = np.zeros(mem.k); X, R = [], []; nenr = 0; kept = []; model = Model(mem, r); gb = np.zeros(0); eta = None; nprox = 0; Lam = None
    for t in range(1, maxsteps + 1):
        k = mem.k; gb = np.r_[gb, [mem.MV[i] @ b for i in range(len(gb), k)]] if len(gb) else mem.coef(b)
        c = np.r_[c, np.zeros(k - len(c))]
        # tolerance: first a rough solve, then relative to the gap that is actually left
        gap = U - L if np.isfinite(L) else 1e-2 * U
        for _ in range(4):
            c, x, Lt, g = model.solve(gb, c, max(inner * np.sqrt(2 * max(gap, 0)), 1e-13 * nb), work * np.sqrt(2 * max(gap, 0)))
            ng = np.linalg.norm(g)
            new = U - max(L, Lt)
            if ng <= max(inner * np.sqrt(2 * max(new, 0)) * 3, 3e-13 * nb) or new <= 0:
                break
            gap = new
        if Lt > L:
            L = Lt; ybest = c @ mem.V[:k]
        regular = t % 2 == 1 or not (prox or direction is not None)
        if prox and not regular:
            eta = mu * np.sqrt(_conjugate(mem, mu, np.eye(k)[-1])[1]) if eta is None else eta * (2.0 if full < 0.7 else 0.5 if full > 1 else 1.0)
            damped = Model(mem, r.damped(eta, xh)); s = np.sqrt(2 * max(U - L, 0))
            cp, x, _, gp = damped.solve(gb, c, max(inner * s, 1e-13 * nb), work * s); nprox += damped.newton
        rn = op.G(x) - b
        dx, dr = x - xh, rn - rh
        Mdr = mem.mass(dr) if mem.mass is not None else dr
        dr2 = dr @ Mdr
        e = r.segment(xh, rh @ Mdr, dx, dr2)
        if prox and not regular:
            full = e
        e = min(1.0, max(0.0, e))
        if hull:
            X.append(x); R.append(rn)
            xh, rh = _hull(X, R, xh, rh, r, dot, hull)
        elif regular or prox:
            xh, rh = xh + e * dx, rh + e * dr
        if direction is None:
            U = min(U, 0.5 * dot(rh, rh) + r(xh))
        else:                                       # xh moves in regular iterations only, because G xh - b has to lie in S; the best point is reported
            xt, rt = (xh, rh) if regular else (xh + e * dx, rh + e * dr)
            Ut = 0.5 * dot(rt, rt) + r(xt)
            if Ut < U or t == 1:
                xb, U = xt, Ut
        gap = (U - L) / (abs(U) if relative else 1.0)
        sec = time.perf_counter() - t0
        res.hist.append((op.cnt - c0, sec, U, L))
        while tols and gap <= tols[0]:
            res.marks.append((tols.pop(0), op.cnt - c0, sec))
        if not tols:
            break
        reset = window and regular and (t - 1) // (2 if prox or direction is not None else 1) % window == 0
        if regular:
            delta = mem.add(rn, coef=c - g)        # V'(Gx-b) is known from the model step
        elif prox:
            delta = mem.add(rn, coef=cp - gp)
        else:
            delta = mem.add(direction(rn - c @ mem.V[:k], x))
        if delta == 0 and regular:                  # nothing to add to S: x minimizes F if the model step was exact
            if ng <= 3e-13 * nb or inner < 1e-12:
                break
            inner *= 1e-2                             # otherwise the error lies in S, and the model step is solved more accurately
            continue
        cv = np.zeros(mem.k); cv[-1] = 1.0            # coordinates of the new direction v
        if reset:
            pad = lambda v, z=0.0: np.r_[v, z]
            cols = [pad(c, np.zeros(mem.k - len(c))), mem.coef(rh), cv]      # y_t, G xh_{t+1} - b, v_{t+1}: also right for inexact steps
            if thick:
                K = mem.P[:mem.k] @ mem.P[:mem.k].T
                cols += list(np.linalg.eigh(K)[1][:, ::-1][:, :thick].T)
            cols += [pad(a, np.zeros(mem.k - len(a))) for item in kept for a in item[1:]]
            C = np.array(cols).T
            s = np.linalg.norm(C, axis=0); C = C[:, s > 0] / s[s > 0]
            q = mem.compress(C); model.reset(); gb = np.zeros(0)
            c = q.T @ pad(c)
            cv = q.T @ cv
            kept = [(pp, q.T @ pad(a, np.zeros(q.shape[0] - len(a))), q.T @ pad(f, np.zeros(q.shape[0] - len(f)))) for pp, a, f in kept]
        if track or enrich:
            ct, p = _conjugate(mem, mu, cv)
            if Lam is None:
                Lam = max(np.log(gap / tols[-1]), 0)
            do = enrich == "always" or (bool(enrich) and nenr + 1 <= enrich * np.sqrt(p) * Lam)
            if do:                                    # S <- S + T_S v,  T_S v = A vt  (vt = v made A-conjugate to S)
                nenr += 1
                k0 = mem.k
                w = op.G(ct @ mem.P[:k0]) / mu
                cw = mem.coef(w)
                nw = mem.add(w)
                if pairs and window:                  # T_S v = vt + G(G* vt)/mu in the enlarged basis
                    kept.append((p, ct, np.r_[ct + cw, nw] if nw else ct + cw))
                    kept = sorted(kept, key=lambda a: -a[0])[:pairs]
            if track:
                res.log.append((delta ** 2 / (dr2 + mu * (dx @ dx)), p, delta, bool(reset), bool(do)))
    res.x, res.U, res.L, res.y, res.solves, res.steps, res.enriched = xh if direction is None else xb, U, L, ybest, op.cnt - c0, t, nenr
    res.newton = model.newton + nprox
    res.converged = not tols
    return res


def _conjugate(mem, mu, cv):
    """p = 1/<v,(A|_S)^{-1} v> and the coordinates of vt = v + (element of S minus v) with <vt, A s> = 0 for s orthogonal to v."""
    P = mem.P[:mem.k]
    z = sla.solve(np.eye(mem.k) + P @ P.T / mu, cv, assume_a="pos", check_finite=False)
    p = 1.0 / (cv @ z)
    return p * z, p


def _hull(X, R, xh, rh, r, dot, h):
    """minimize F over the convex hull of xh and the last h iterates (active-set / projected Newton on a small QP)."""
    from spancut.smallqp import simplex_qp
    if len(X) > h:
        X.pop(0); R.pop(0)
    Xm, Rm = np.array(X + [xh]), np.array(R + [rh])
    if r.beta:
        raise NotImplementedError("hull averaging with an l1 term")
    Q = np.array([[dot(a, c) for c in Rm] for a in Rm]) + r.mu * Xm @ Xm.T
    q = Xm @ r.lin if r.lin is not None else np.zeros(len(Xm))
    a = simplex_qp(Q, q)
    xc, rc = a @ Xm, a @ Rm
    return (xc, rc) if 0.5 * dot(rc, rc) + r(xc) <= 0.5 * dot(rh, rh) + r(xh) else (xh, rh)
