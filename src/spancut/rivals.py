"""Matrix-free rivals of SpanCut for   min F(x) = 1/2|Gx-b|^2 + mu/2|x|^2  on the box [l,u],  counted in operator products.

Every method gets a `Run`, which counts the products with G and G* (one product = one PDE solve), measures the true error of
every point offered by the method off the count, and collects the bounds that the method can compute without a product:
upper bounds F(x) for points with known Gx and lower bounds D(y) = -1/2|y|^2 - <y,b> + min_x (r(x) + <G*y,x>).
The observation space is rescaled once so that its inner product is Euclidean (diagonal mass matrix).
A method runs until the Run raises Done; none of the methods needs a stopping rule of its own.

    fista      accelerated proximal gradient with backtracking, strong convexity and adaptive restart; with `sketch=q` in the
               metric lam I + mu I + W W', W W' = Nystroem approximation of G*G from a Gaussian sketch (2q products)
    lbfgs_dual L-BFGS on the smooth concave dual; the line search is exact and free (two products per step)
    lbfgsb     L-BFGS-B on the primal (scipy)
    ssn        semismooth Newton-CG for the reduced optimality system in the observation space, exact free line search
    pdas       primal-dual active set method on the control space with CG on the inactive set
    mprgp      modified proportioning with reduced gradient projections (Dostal)
    spg        projected gradients with spectral step lengths (Birgin, Martinez, Raydan)
    fcgcg      fully corrective generalized conditional gradient method
"""
import numpy as np
import scipy.linalg as sla


class Done(Exception):
    pass


class Run:
    def __init__(self, op, b, mu, l, u, Fs, cap=1000, tol=1e-6):
        n = op.n
        self.op, self.mu, self.Fs, self.cap, self.tol = op, mu, Fs, cap, tol
        self.l, self.u = np.broadcast_to(l, n).astype(float), np.broadcast_to(u, n).astype(float)
        self.s = np.sqrt(op.M(np.ones(op.m))) if hasattr(op, "M") else 1.0
        self.b = self.s * b
        self.cnt, self.err, self.gap = 0, [], []          # err, gap: (products, best value so far)
        self.U, self.L, self.best, self.xa, self._seen = np.inf, -np.inf, np.inf, None, (None, None)

    def _count(self):
        if self.cnt >= self.cap:
            raise Done
        self.cnt += 1

    def G(self, x):
        self._count()
        return self._seen[1] if x is self._seen[0] else self.s * self.op.G(x)        # saves time only, the product is counted

    def Gt(self, y):
        self._count(); return self.op.Gt(y / self.s)

    def point(self, x):
        """the method could return x now: true relative error, not counted."""
        self._seen = (x, self.s * self.op.G(x)); r = self._seen[1] - self.b
        e = (0.5 * r @ r + 0.5 * self.mu * x @ x - self.Fs) / self.Fs
        if e < self.best:
            self.best = e; self.err.append((self.cnt, float(e))); self._halt()

    def upper(self, x, Gx):
        r = Gx - self.b; self.U = min(self.U, 0.5 * r @ r + 0.5 * self.mu * x @ x); self._gap()

    def lower(self, y, q):
        """q = G*y"""
        x = self.x(q); self.L = max(self.L, -0.5 * y @ y - y @ self.b + 0.5 * self.mu * x @ x + q @ x); self._gap()

    def _gap(self):
        g = (self.U - self.L) / self.U if np.isfinite(self.U) else np.inf
        if np.isfinite(g) and (not self.gap or g < self.gap[-1][1]):
            self.gap.append((self.cnt, float(g))); self._halt()

    def _halt(self):
        if self.best <= self.tol and self.gap and self.gap[-1][1] <= self.tol:
            raise Done

    def x(self, q):
        """argmin mu/2|x|^2 + <q,x> on the box"""
        return np.clip(-q / self.mu, self.l, self.u)

    def average(self, x, Gx):
        """primal recovery for the dual methods: best point on the segment from the last average to x (free, Gx is known)."""
        self.upper(x, Gx)
        if self.xa is None:
            self.xa, self.Ga = x, Gx; return
        dx, dr = x - self.xa, Gx - self.Ga
        a = dr @ dr + self.mu * dx @ dx
        e = min(1.0, max(0.0, -((self.Ga - self.b) @ dr + self.mu * self.xa @ dx) / a)) if a > 0 else 0.0
        self.xa, self.Ga = self.xa + e * dx, self.Ga + e * dr
        self.upper(self.xa, self.Ga); self.point(self.xa)


def zero(R):
    x = np.clip(np.zeros(R.op.n), R.l, R.u)
    return x, (R.G(x) if x.any() else np.zeros(R.op.m))


# ------------------------------------------------------------------------------------------- accelerated proximal gradient


class LowRankProx:
    """argmin kap/2|x|^2 + <p,x> + 1/2|P x - h|^2 on the box: semismooth Newton for c = P x - h (dimension = rows of P)."""

    def __init__(self, P, l, u):
        self.P, self.l, self.u, self.c = P, l, u, np.zeros(len(P))
        self.K, self.act = np.zeros((len(P),) * 2), np.zeros(P.shape[1], bool)

    def _gram(self, act):
        i = np.flatnonzero(act != self.act)
        if len(i) > 0.5 * act.sum():
            A = self.P[:, act]; self.K = A @ A.T
        elif len(i):
            A = self.P[:, i]; self.K = self.K + (A * np.where(act[i], 1.0, -1.0)) @ A.T
        self.act = act
        return self.K

    def __call__(self, kap, p, h):
        def ev(c):
            q = p + c @ self.P; x = np.clip(-q / kap, self.l, self.u)
            return x, (x > self.l) & (x < self.u), 0.5 * c @ c + c @ h - 0.5 * kap * x @ x - q @ x
        c = self.c; x, act, f = ev(c); g = c + h - self.P @ x; g0 = np.linalg.norm(h) + np.linalg.norm(c)
        for _ in range(50):
            ng = np.linalg.norm(g)
            if ng <= 1e-11 * g0:
                break
            d = -sla.solve(np.eye(len(c)) + self._gram(act) / kap, g, assume_a="pos"); a = 1.0
            while True:
                cn = c + a * d; xn, an, fn = ev(cn); gn = cn + h - self.P @ xn
                if fn <= f + 1e-4 * a * (g @ d) or np.linalg.norm(gn) < 0.9 * ng or a < 1e-8:
                    break
                a /= 2
            if a < 1e-8:
                break
            c, x, act, f, g = cn, xn, an, fn, gn
        self.c = c
        return x


def nystroem(R, q, seed=0, krylov=False):
    """V = orth(G Omega), W = G*V (rows): W'W = G*Pi G is the Nystroem approximation of G*G; 2q products.
    krylov: V = orthonormal basis of span{b, GG*b, ..., (GG*)^(q-1) b} instead (2q-1 products)."""
    if krylov:
        V, W = [R.b / np.linalg.norm(R.b)], []
        while True:
            W.append(R.Gt(V[-1]))
            if len(W) == q:
                return np.array(V), np.array(W)
            v = R.G(W[-1])
            for _ in range(2):
                v = v - (np.array(V) @ v) @ np.array(V)
            V.append(v / np.linalg.norm(v))
    Om = np.random.default_rng(seed).standard_normal((q, R.op.n))
    V = np.linalg.qr(np.array([R.G(o) for o in Om]).T)[0].T
    return V, np.array([R.Gt(v) for v in V])


def fista(R, strong=True, down=0.9, restart="grad", sketch=0, seed=0, krylov=False, stop=None):
    """strong=False: momentum without knowledge of mu (parameter free, relies on the restarts).
    Backtracking costs no product when the step is accepted (Gz is a combination of known products); lam is lowered by the
    factor `down` after every step and raised to the observed curvature when the test fails (one more product).
    stop=s: return the last Gz-b and G*(Gz-b) after s products (warm start of other methods)."""
    mu, l, u, b = R.mu, R.l, R.u, R.b
    lam = None
    if sketch:
        V, W = nystroem(R, sketch, seed, krylov); prox = LowRankProx(W, l, u)
        lam = max(np.linalg.eigvalsh(W @ W.T)[0], 1e-3 * mu)
        x = prox(mu, np.zeros(R.op.n), V @ b); R.point(x); Gx = R.G(x); R.upper(x, Gx)
    else:
        x, Gx = zero(R)
    Wt = (lambda v: W @ v) if sketch else (lambda v: np.zeros(0))
    z, Gz, t = x, Gx, 1.0
    Fx = np.inf
    while True:
        rz = Gz - b; q = R.Gt(rz); R.lower(rz, q)
        if stop and R.cnt >= stop:
            return rz, q
        if lam is None:
            lam = (q @ q) / (rz @ rz)
        while True:
            if sketch:
                xn = prox(mu + lam, q - lam * z, W @ z)
            else:
                xn = np.clip((lam * z - q) / (lam + mu), l, u)
            R.point(xn); Gn = R.G(xn); R.upper(xn, Gn)
            d = xn - z; Wd = Wt(d); need = np.sum((Gn - Gz) ** 2) - Wd @ Wd; dd = d @ d
            if need <= lam * dd * (1 + 1e-10) + 1e-13 * (rz @ rz):
                break
            lam = max(1.2 * lam, need / dd)
        s = xn - x; rn = Gn - b; Fn = 0.5 * rn @ rn + 0.5 * mu * xn @ xn
        bad = -(lam * (d @ s) + Wd @ Wt(s)) > 0 if restart == "grad" else Fn > Fx if restart == "fun" else False
        if bad:
            t = 1.0
        new = max(lam * down, 1e-3 * mu); k = mu / (lam + mu) if strong else 0.0
        tn = (1 - k * t * t + np.sqrt((1 - k * t * t) ** 2 + 4 * t * t * new / lam)) / 2
        be = 0.0 if bad else (t - 1) / tn * ((lam + mu - tn * mu) / lam if strong else 1.0)
        be = min(max(be, 0.0), 1.0)
        z, Gz = xn + be * s, Gn + be * (Gn - Gx)
        x, Gx, t, lam, Fx = xn, Gn, tn, new, Fn


# --------------------------------------------------------------------------------------------------------- dual methods


def exact_step(R, y, d, q, dq):
    """minimizer a of the convex function -D(y + a d) (root of a monotone piecewise linear function), no product."""
    s0, s1 = (y + R.b) @ d, d @ d; lo, hi, a = 0.0, np.inf, 1.0
    for _ in range(60):
        x = R.x(q + a * dq); g = s0 + a * s1 - x @ dq
        if abs(g) <= 1e-13 * (abs(s0) + a * s1):
            break
        lo, hi = (a, hi) if g < 0 else (lo, a)
        free = (x > R.l) & (x < R.u)
        an = a - g / (s1 + dq[free] @ dq[free] / R.mu)
        if not lo < an < hi:
            an = 2 * a if hi == np.inf else 0.5 * (lo + hi)
        if an == a:
            break
        a = an
    return a


def dual_start(R, scaled):
    """y = -a b with a = 1 (the residual of x = 0) or the best a; one product."""
    d = -R.b; dq = R.Gt(d); a = exact_step(R, 0 * d, d, 0 * dq, dq) if scaled else 1.0
    return a * d, a * dq


def lbfgs_dual(R, memory=10, h0="one", scaled=False):
    """h0: initial matrix, 'one' = identity (the Hessian is I + compact) or 'bb' = the usual scaling s'y/y'y."""
    y, q = dual_start(R, scaled); S = []
    x = R.x(q); R.lower(y, q); R.point(x); Gx = R.G(x); R.average(x, Gx); g = y + R.b - Gx
    while True:
        d = -g; al = []
        for s, v, rho in reversed(S):
            al.append(rho * (s @ d)); d = d - al[-1] * v
        if S and h0 == "bb":
            d = d * (S[-1][0] @ S[-1][1]) / (S[-1][1] @ S[-1][1])
        for (s, v, rho), a in zip(S, reversed(al)):
            d = d + (a - rho * (v @ d)) * s
        if g @ d >= 0:
            S, d = [], -g
        dq = R.Gt(d); a = exact_step(R, y, d, q, dq)
        y, q = y + a * d, q + a * dq
        x = R.x(q); R.lower(y, q); R.point(x); Gx = R.G(x); R.average(x, Gx)
        gn = y + R.b - Gx; s, v = a * d, gn - g; sv = s @ v
        if sv > 1e-14 * np.sqrt((s @ s) * (v @ v)):
            S = (S + [(s, v, 1 / sv)])[-memory:]
        elif not s.any():
            raise Done
        g = gn


def ncg_dual(R, beta="pr", scaled=False):
    """Nonlinear conjugate gradients with exact line search: 'pr' = Polak-Ribiere+, 'fr' = Fletcher-Reeves, 'hybrid' = max(0, min(pr, fr)).
    With an exact line search Hestenes-Stiefel and Hager-Zhang are equal to Polak-Ribiere, Dai-Yuan to Fletcher-Reeves."""
    y, q = dual_start(R, scaled); d = dq = None; g = None
    while True:
        x = R.x(q); R.lower(y, q); R.point(x); Gx = R.G(x); R.average(x, Gx)
        gn = y + R.b - Gx; qn = R.Gt(gn)
        if not gn.any():
            raise Done
        if g is not None:
            fr = (gn @ gn) / (g @ g); pr = max(0.0, (gn @ (gn - g)) / (g @ g)); be = dict(pr=pr, fr=fr, hybrid=min(pr, fr))[beta]
            d, dq = -gn + be * d, -qn + be * dq
        if g is None or gn @ d >= 0:
            d, dq = -gn, -qn
        a = exact_step(R, y, d, q, dq); y, q, g = y + a * d, q + a * dq, gn


def ssn(R, eta=0.1, ew=True, recycle=0, mus=(), ptol=0.1, scaled=False, warm=0):
    """Newton-CG for y + b - G x(G*y) = 0: two products per CG step, one per Newton step.  eta: forcing term, ew: reduced
    superlinearly (Eisenstat-Walker, choice 2).  recycle=j: L-BFGS preconditioner built from the last j CG steps
    (Morales-Nocedal).  mus: decreasing regularization parameters solved to a residual reduction of ptol before mu.
    warm=w: the first w products are spent on `fista`, whose last residual starts the Newton method."""
    y, q = fista(R, stop=warm) if warm else dual_start(R, scaled); pairs = []; final = R.mu

    def pre(r):
        al = []
        for s, v, rho in reversed(pairs):
            al.append(rho * (s @ r)); r = r - al[-1] * v
        for (s, v, rho), a in zip(pairs, reversed(al)):
            r = r + (a - rho * (v @ r)) * s
        return r
    for m in list(mus) + [final]:
        old = None; first = None; pairs = []
        while True:
            z = np.clip(-q / m, R.l, R.u)
            if m == final:
                R.lower(y, q); R.point(z)
            Gz = R.G(z); R.average(z, Gz)
            g = y + R.b - Gz; ng = np.linalg.norm(g); first = first or ng
            if ng == 0:
                raise Done
            if m != final and ng <= ptol * first and old is not None:
                break
            et = eta if (not ew or old is None) else min(eta, max(0.9 * (ng / old) ** 1.5, 1e-6)); old = ng
            free = (z > R.l) & (z < R.u)
            d, dq, r = np.zeros_like(y), np.zeros_like(q), -g; w = pre(r); p = w; rw = r @ w; new = []
            while True:
                qp = R.Gt(p); Hp = p + R.G(qp * free) / m; pHp = p @ Hp; a = rw / pHp
                d, dq, r = d + a * p, dq + a * qp, r - a * Hp
                if recycle:
                    new = (new + [(p, Hp, 1 / pHp)])[-recycle:]
                if np.linalg.norm(r) <= et * ng:
                    break
                w = pre(r); rn = r @ w; p = w + rn / rw * p; rw = rn
            if recycle:
                pairs = (pairs + new)[-recycle:]
            R.mu = m; a = exact_step(R, y, d, q, dq); R.mu = final
            y, q = y + a * d, q + a * dq


# ------------------------------------------------------------------------------------------------------- primal methods


def lbfgsb(R, memory=10, scale=None):
    """scipy's L-BFGS-B for F/scale (default mu, for which the Hessian is I + G*G/mu)."""
    from scipy.optimize import fmin_l_bfgs_b
    sc = scale or R.mu

    def f(x):
        x = np.clip(x, R.l, R.u)
        R.point(x); Gx = R.G(x) if x.any() else np.zeros(R.op.m); R.upper(x, Gx); r = Gx - R.b; q = R.Gt(r); R.lower(r, q)
        return (0.5 * r @ r + 0.5 * R.mu * x @ x) / sc, (q + R.mu * x) / sc
    x = np.clip(np.zeros(R.op.n), R.l, R.u)
    for _ in range(20):                                    # restarts only if the line search gives up
        x, _, info = fmin_l_bfgs_b(f, x, bounds=np.c_[R.l, R.u], m=memory, factr=0, pgtol=0, maxfun=10 ** 6, maxiter=10 ** 6)
    raise Done


def pdas(R, eta=0.1, mus=(), safe=True):
    """active sets from -q/mu, then CG for the inactive coordinates, warm started; CG reduces the residual of the optimality
    system by eta.  Products with full vectors keep Gx and q = G*(Gx-b) up to date; a change of the sets costs two products.
    safe: exact line searches from the last feasible point to the point after the change of sets (a descent direction) and on to
    the clipped CG result (two more products if clipping changes it); without this the method cycles on most problems.
    mus: decreasing regularization parameters, one step each, before mu."""
    x, Gx = zero(R); r = Gx - R.b; q = R.Gt(r); mus = list(mus)

    def segment(m, a, b):
        dx, dr = b[0] - a[0], b[1] - a[1]; c = dr @ dr + m * dx @ dx
        e = min(1.0, max(0.0, -(a[1] @ dr + m * a[0] @ dx) / c)) if c > 0 else 0.0
        return tuple(v + e * (w - v) for v, w in zip(a, b))
    while True:
        m = mus.pop(0) if mus else R.mu
        t = -q / m; free = (t > R.l) & (t < R.u); old = (x, r, q)
        xn = np.where(free, x, np.clip(t, R.l, R.u)); d = xn - x
        tol = eta * m * np.linalg.norm(x - np.clip(t, R.l, R.u)); k = 0
        if d.any():
            Gd = R.G(d); x, r = xn, r + Gd; q = q + R.Gt(Gd)
        mid = (x, r, q)
        g = np.where(free, -(q + m * x), 0.0); p = g; gg = g @ g
        while gg > 0 and (k == 0 or np.sqrt(gg) > tol):
            Gp = R.G(p); a = gg / (Gp @ Gp + m * p @ p); x, r = x + a * p, r + a * Gp
            Ap = R.Gt(Gp); q = q + a * Ap; g = g - a * (np.where(free, Ap, 0.0) + m * p)
            gn = g @ g; p = g + gn / gg * p; gg = gn; k += 1
        if k == 0 and not d.any() and m == R.mu:
            raise Done
        xc = np.clip(x, R.l, R.u); R.lower(r, q); R.point(xc); R.point(R.x(q)); same = (xc == x).all()
        if safe:
            if not same:
                r = R.G(xc) - R.b; q = R.Gt(r); R.lower(r, q); R.upper(xc, r + R.b)
            x, r, q = segment(m, segment(m, old, mid), (xc, r, q)); R.point(x)
        if safe or same:
            R.upper(x, r + R.b); R.lower(r, q)


def mprgp(R, gamma=1.0, expansion="step", power=2):
    """expansion: 'step' = fixed step 1.95/|A| (|A| from `power` power iterations and the observed Rayleigh quotients),
    'cg' = projected full conjugate gradient step.  One product with A = G*G + mu I = two products."""
    mu, l, u = R.mu, R.l, R.u; x, Gx = zero(R); r = Gx - R.b; q = R.Gt(r); v = q; nA = mu
    for _ in range(power):
        w = R.G(v); nA = max(nA, mu + (w @ w) / (v @ v)); v = R.Gt(w)

    def A(d):
        nonlocal nA
        Gd = R.G(d); nA = max(nA, mu + (Gd @ Gd) / (d @ d))
        return Gd, R.Gt(Gd)

    def move(a, d, Gd, Qd):
        nonlocal x, r, q
        x = np.clip(x - a * d, l, u); r = r - a * Gd; q = q - a * Qd

    def feasible(d):
        with np.errstate(divide="ignore", invalid="ignore"):
            s = np.where(d > 0, (x - l) / d, np.where(d < 0, (x - u) / d, np.inf))
        return s.min()
    parts = lambda g: (np.where((x > l) & (x < u), g, 0.0), np.where(x <= l, np.minimum(g, 0), np.where(x >= u, np.maximum(g, 0), 0.0)))
    g = q + mu * x; ph, be = parts(g); p = ph
    while True:
        R.point(x); R.upper(x, r + R.b); R.lower(r, q)
        ab = 1.95 / nA
        red = np.where(ph > 0, np.minimum(ph, (x - l) / ab), np.maximum(ph, (x - u) / ab))
        if not (ph.any() or be.any()):
            raise Done
        if be @ be <= gamma ** 2 * (red @ ph):
            Gp, Qp = A(p); pAp = Gp @ Gp + mu * p @ p; a = (g @ p) / pAp; af = feasible(p)
            if a <= af:
                move(a, p, Gp, Qp); g = q + mu * x; ph, be = parts(g)
                p = ph - (ph @ (Qp + mu * p)) / pAp * p
                continue
            if expansion == "cg":
                xn = np.clip(x - a * p, l, u)
            else:
                move(af, p, Gp, Qp); g = q + mu * x; ph, _ = parts(g)
                xn = np.clip(x - 1.95 / nA * ph, l, u)
            d = x - xn
            if d.any():
                Gd, Qd = A(d); move(1.0, d, Gd, Qd)
        else:
            Gd, Qd = A(be); a = min((g @ be) / (Gd @ Gd + mu * be @ be), feasible(be)); move(a, be, Gd, Qd)
        g = q + mu * x; ph, be = parts(g); p = ph


def spg(R, step="bb1", past=10):
    """projected gradients with spectral step lengths: d = P(x - a g) - x, new point x + e d, two products per step.
    step: 'bb1' = <s,s>/<s,y>, 'bb2' = <s,y>/<y,y>, 'abbmin' = adaptive alternation of the two (Frassoldati, Zanni, Zanghirati);
    past: nonmonotone line search with the last `past` values (Birgin, Martinez, Raydan); 0: exact line search on [x, x + d].
    The first a minimizes F along -g without the bounds, which takes one more product.
    F is quadratic on the box, so the line search needs no product besides Gd."""
    mu = R.mu; x, Gx = zero(R); r = Gx - R.b; q = R.Gt(r); g = q + mu * x; f = 0.5 * r @ r + 0.5 * mu * x @ x
    Gg = R.G(g); a = g @ g / (Gg @ Gg + mu * g @ g); F, last, tau = [f], [], 0.5
    while True:
        R.point(x); R.upper(x, r + R.b); R.lower(r, q)
        d = np.clip(x - a * g, R.l, R.u) - x; gd = g @ d
        if gd >= 0:
            raise Done
        Gd = R.G(d); c = Gd @ Gd + mu * d @ d                          # F(x + e d) = f + e gd + e^2 c / 2
        e = min(1.0, -gd / c)
        if past:
            e, ref = 1.0, max(F[-past:])
            while f + e * gd + 0.5 * e * e * c > ref + 1e-4 * e * gd:
                e = min(max(-gd / c, 0.1 * e), 0.5 * e)                # minimizer of the quadratic function, safeguarded
        x = x + e * d; r = r + e * Gd; f = 0.5 * r @ r + 0.5 * mu * x @ x; F.append(f)
        R.point(x); R.upper(x, r + R.b)
        q = R.Gt(r); gn = q + mu * x; y = (gn - g) / e; g = gn          # y = (G*G + mu) d
        b1, b2 = d @ d / c, c / (y @ y); last = (last + [b2])[-3:]
        if step == "abbmin":
            small = b2 / b1 < tau; a = min(last) if small else b1; tau *= 0.9 if small else 1.1
        else:
            a = b1 if step == "bb1" else b2


def fcgcg(R, keep=150):
    """atoms x(G*(Gx-b)); after every new atom F is minimized over the convex hull of the stored atoms (at most `keep`)."""
    from spancut.smallqp import simplex_qp
    x, Gx = zero(R); X, Y = [x], [Gx]; r = Gx - R.b
    while True:
        q = R.Gt(r); R.lower(r, q); v = R.x(q); R.point(v); Gv = R.G(v); R.upper(v, Gv); X.append(v); Y.append(Gv)
        Xm, Rm = np.array(X), np.array(Y) - R.b
        w = simplex_qp(Rm @ Rm.T + R.mu * Xm @ Xm.T, np.zeros(len(X)))
        on = np.argsort(-w); on = on[w[on] > 1e-12]; w = w[on] / w[on].sum()
        X, Y = [X[i] for i in on], [Y[i] for i in on]
        x = w @ np.array(X); y = w @ np.array(Y); r = y - R.b
        if len(X) > keep:                                  # the atoms with the smallest weights are merged into one
            v = w[keep - 1:] / w[keep - 1:].sum()
            X, Y = X[:keep - 1] + [v @ np.array(X[keep - 1:])], Y[:keep - 1] + [v @ np.array(Y[keep - 1:])]
        R.point(x); R.upper(x, r + R.b)
